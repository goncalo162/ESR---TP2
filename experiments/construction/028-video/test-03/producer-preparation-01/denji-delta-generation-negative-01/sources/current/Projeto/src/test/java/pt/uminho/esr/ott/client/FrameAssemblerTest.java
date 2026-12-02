package pt.uminho.esr.ott.client;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.Timeout;
import pt.uminho.esr.ott.config.RuntimeConfiguration;
import pt.uminho.esr.ott.protocol.ProtocolException;
import pt.uminho.esr.ott.streaming.StreamPacket;

import java.nio.ByteBuffer;
import java.time.Duration;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HexFormat;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicReference;
import java.util.function.Function;
import java.util.function.LongSupplier;

import static org.junit.jupiter.api.Assertions.*;
import static pt.uminho.esr.ott.client.FrameAssembler.*;

@Timeout(10)
class FrameAssemblerTest
{
    //* === Atributos e Variáveis === *
    private static final UUID STREAM = new UUID(0, 1);
    private static final UUID OTHER = new UUID(0, 2);
    private static final UUID EPOCH = new UUID(0, 10);
    private static final UUID NEXT_EPOCH = new UUID(0, 11);
    private static final long D = 250_000_000L;



    //* === Reordenação e Coerência === *

    @Test
    void F01_allThreeFragmentPermutationsRecoverIndependentBytes()
    {
        byte[] expected = pattern(2275);
        int[][] orders = {{0, 1, 2}, {0, 2, 1}, {1, 0, 2}, {1, 2, 0}, {2, 0, 1}, {2, 1, 0}};
        for(int[] order : orders)
        {
            try(Rig rig = new Rig(8))
            {
                for(int index : order)
                {
                    rig.put(7, expected, index);
                }
                assertEquals(List.of(7L), rig.sequences());
                Frame output = rig.frames.getFirst();
                assertArrayEquals(expected, output.bytes());
                assertEquals(70, output.mediaTimeUs());
                assertEquals(STREAM, output.streamId());
                assertEquals(EPOCH, output.serverEpoch());
                assertEquals(0, rig.assembler.snapshot().reservedBytes());
            }
        }
    }


    @Test
    void F02_malformedWireStopsAtRealCodecBeforeAnyAssemblerReservation()
    {
        byte[] valid = HexFormat.of().parseHex("4f54543101000040"
                + "00000000000000000000000000000001" + "0000000000000000000000000000000a"
                + "0000000000000000" + "0000000000000000" + "00000001" + "0000" + "0001" + "2a");
        List<byte[]> negatives = new ArrayList<>();
        negatives.add(Arrays.copyOf(valid, 64));
        for(int offset : new int[]{0, 4, 5, 6, 56, 60, 62})
        {
            byte[] invalid = valid.clone();
            invalid[offset] ^= 0x20;
            negatives.add(invalid);
        }
        byte[] negativeSeq = valid.clone();
        ByteBuffer.wrap(negativeSeq).putLong(40, -1);
        negatives.add(negativeSeq);
        byte[] hugeFrame = valid.clone();
        ByteBuffer.wrap(hugeFrame).putInt(56, -1);
        negatives.add(hugeFrame);
        try(Rig rig = new Rig(8))
        {
            Snapshot before = rig.assembler.snapshot();
            for(byte[] invalid : negatives)
            {
                assertThrows(ProtocolException.class, () -> rig.assembler.accept(rig.handle,
                        StreamPacket.decode(invalid)));
                assertSame(before, rig.assembler.snapshot());
                assertEquals(0, rig.clock.reads);
            }
            assertThrows(NullPointerException.class, () -> rig.assembler.accept(rig.handle, null));
            assertSame(before, rig.assembler.snapshot());
            assertEquals(Disposition.ACCEPTED,
                    rig.assembler.accept(rig.handle, assertDoesNotThrow(() -> StreamPacket.decode(valid))).disposition());
            assertArrayEquals(new byte[]{42}, rig.frames.getFirst().bytes());
        }
    }


    @Test
    void F02_maximumFrameAndLastFragmentAreBoundedAndExact()
    {
        byte[] expected = pattern(2_097_152);
        try(Rig rig = new Rig(8))
        {
            for(int index = 1846; index >= 0; index--)
            {
                rig.put(1, expected, index);
                rig.bounds();
            }
            assertArrayEquals(expected, rig.frames.getFirst().bytes());
            assertEquals(1, rig.frames.size());
            assertTrue(rig.assembler.nextDeadline().isEmpty());
        }
    }


    @Test
    void F03_duplicatesNeverExtendDeadlineOrRepeatOutput()
    {
        byte[] bytes = pattern(1137);
        try(Rig rig = new Rig(8))
        {
            rig.put(10, bytes, 0);
            Deadline initial = rig.assembler.nextDeadline().orElseThrow();
            rig.clock.now = D - 1;
            StepResult duplicate = rig.put(10, bytes, 0);
            assertEquals(Disposition.DUPLICATE, duplicate.disposition());
            assertEquals(1137, rig.assembler.snapshot().reservedBytes());
            assertEquals(initial, rig.assembler.nextDeadline().orElseThrow());
            assertEquals(1, rig.assembler.snapshot().frames().getFirst().receivedCount());
            rig.put(10, bytes, 1);
            assertEquals(Reason.ALREADY_OFFERED, rig.put(10, bytes, 0).reason());
            assertEquals(List.of(10L), rig.sequences());
            assertEquals(1, rig.assembler.snapshot().metrics().attempts());
        }
    }


    @Test
    void F04_conflictingPayloadFinalizesKeyAndAnotherFrameContinues()
    {
        byte[] bytes = pattern(1137);
        try(Rig rig = new Rig(8))
        {
            rig.put(4, bytes, 0);
            byte[] changed = bytes.clone();
            changed[0] ^= 1;
            assertEquals(Reason.PAYLOAD_CONFLICT, rig.put(4, changed, 0).reason());
            assertEquals(Reason.FINALIZED, rig.put(4, bytes, 1).reason());
            assertEquals(0, rig.assembler.snapshot().assemblies());
            assertEquals(1, rig.count(Reason.PAYLOAD_CONFLICT));
            rig.put(5, new byte[]{9}, 0);
            assertEquals(List.of(5L), rig.sequences());
        }
    }


    @Test
    void F05_contradictoryTimeLengthAndCountTerminateWholeAssembly()
    {
        for(int variant = 0; variant < 3; variant++)
        {
            try(Rig rig = new Rig(8))
            {
                rig.put(3, pattern(1137), 0);
                int length = variant == 0 ? 1137 : variant == 1 ? 1138 : 2273;
                StreamPacket changed = packet(STREAM, EPOCH, 3, variant == 0 ? 31 : 30,
                        pattern(length), 0);
                assertEquals(Reason.METADATA_CONFLICT, rig.assembler.accept(rig.handle, changed).reason());
                assertEquals(0, rig.assembler.snapshot().reservedBytes());
                assertEquals(1, rig.count(Reason.METADATA_CONFLICT));
                assertEquals(Reason.FINALIZED, rig.put(3, pattern(1137), 1).reason());
            }
        }
    }


    @Test
    void F05_readyFrameWithContradictoryMetadataCannotEscapeBehindHead()
    {
        try(Rig rig = new Rig(8))
        {
            rig.put(10, pattern(1137), 0);
            rig.put(11, new byte[]{11}, 0);
            assertEquals(Reason.METADATA_CONFLICT, rig.assembler.accept(rig.handle,
                    packet(STREAM, EPOCH, 11, 111, new byte[]{11}, 0)).reason());
            rig.put(10, pattern(1137), 1);
            assertEquals(List.of(10L), rig.sequences());
            assertEquals(Reason.FINALIZED, rig.put(11, new byte[]{11}, 0).reason());
        }
    }



    //* === Tempo e Ordenação === *

    @Test
    void F06_deadlineBoundaryPrecedesLateFragmentAndCannotReopen()
    {
        try(Rig rig = new Rig(8))
        {
            rig.put(1, pattern(1137), 0);
            rig.clock.now = D - 1;
            rig.tick();
            assertEquals(1, rig.assembler.snapshot().assemblies());
            assertEquals(1, rig.assembler.nextDeadline().orElseThrow().remainingNanos(rig.clock.now));
            rig.clock.now = D;
            assertEquals(Reason.FINALIZED, rig.put(1, pattern(1137), 1).reason());
            assertEquals(1, rig.count(Reason.FRAME_TIMEOUT));
            assertTrue(rig.frames.isEmpty());
            assertTrue(rig.assembler.nextDeadline().isEmpty());
        }
    }


    @Test
    void F07_timeAdvanceWithoutDatagramsExpiresAndDrains()
    {
        try(Rig rig = new Rig(8))
        {
            rig.put(10, pattern(1137), 0);
            rig.clock.now = 10_000_000;
            rig.put(11, new byte[]{11}, 0);
            rig.clock.now = D;
            StepResult tick = rig.tick();
            assertEquals(1, tick.discarded());
            assertEquals(1, tick.admitted());
            assertEquals(List.of(11L), rig.sequences());
            assertEquals(0, rig.assembler.snapshot().reservedBytes());
            assertTrue(rig.assembler.nextDeadline().isEmpty());
            rig.tick();
            assertEquals(1, rig.frames.size());
        }
    }


    @Test
    void F08_readyWhoseOwnDeadlineExpiresIsNotSavedByYoungerPartial()
    {
        try(Rig rig = new Rig(8))
        {
            byte[] bytes = pattern(1137);
            rig.put(11, bytes, 0);
            rig.clock.now = 10_000_000;
            rig.put(10, bytes, 0);
            rig.put(11, bytes, 1);
            assertEquals(1, rig.assembler.snapshot().ready());
            rig.clock.now = D;
            rig.tick();
            assertTrue(rig.frames.isEmpty());
            assertEquals(1, rig.count(Reason.ORDER_WAIT_EXPIRED));
            assertEquals(0, rig.count(Reason.FRAME_TIMEOUT));
            assertEquals(List.of(10L), rig.pending());
            rig.clock.now += 10_000_000;
            rig.tick();
            assertEquals(1, rig.count(Reason.FRAME_TIMEOUT));
        }
    }


    @Test
    void F08_maintenanceExpiresAllResidentsBeforeAnyDrain()
    {
        try(Rig rig = new Rig(8))
        {
            rig.put(10, pattern(1137), 0);
            rig.put(11, new byte[]{11}, 0);
            rig.clock.now = D;
            rig.tick();
            assertTrue(rig.frames.isEmpty());
            assertEquals(1, rig.count(Reason.FRAME_TIMEOUT));
            assertEquals(1, rig.count(Reason.ORDER_WAIT_EXPIRED));
        }
    }


    @Test
    void F09_joinInMiddleAndUnobservedGapsNeverReserveHoles()
    {
        try(Rig rig = new Rig(8))
        {
            rig.put(100, new byte[]{1}, 0);
            rig.put(200, new byte[]{2}, 0);
            assertEquals(List.of(100L, 200L), rig.sequences());
            assertEquals(0, rig.assembler.snapshot().assemblies());
            assertEquals(Reason.ALREADY_OFFERED, rig.put(199, new byte[]{3}, 0).reason());
        }
    }


    @Test
    void F10_maxSequenceOffersOnceAndOnlyTrustedEpochRestarts()
    {
        try(Rig rig = new Rig(8))
        {
            StreamPacket max = packet(STREAM, EPOCH, Long.MAX_VALUE, 0, new byte[]{42}, 0);
            rig.assembler.accept(rig.handle, max);
            assertEquals(List.of(Long.MAX_VALUE), rig.sequences());
            assertEquals(Reason.ALREADY_OFFERED, rig.assembler.accept(rig.handle, max).reason());
            rig.handle = rig.assembler.installContext(1, NEXT_EPOCH).handle().orElseThrow();
            rig.assembler.accept(rig.handle, packet(STREAM, NEXT_EPOCH, 0, 0, new byte[]{1}, 0));
            assertEquals(List.of(Long.MAX_VALUE, 0L), rig.sequences());
        }
    }



    //* === Capacidade e Horizonte === *

    @Test
    void F11_equalAgeEvictionUsesAdmissionOrderNotSequenceOrLastFragment()
    {
        try(Rig rig = new Rig(2))
        {
            byte[] bytes = pattern(1137);
            rig.put(20, bytes, 0);
            rig.put(10, bytes, 0);
            rig.put(20, bytes, 0);
            rig.put(30, bytes, 0);
            assertEquals(List.of(10L, 30L), rig.pending());
            assertEquals(Reason.FINALIZED, rig.put(20, bytes, 1).reason());
            rig.put(40, bytes, 0);
            assertEquals(List.of(30L, 40L), rig.pending());
            assertEquals(2, rig.count(Reason.REASSEMBLY_OVERFLOW));
        }
    }


    @Test
    void F11_maintenanceAndDrainReleaseSpaceBeforeOverflow()
    {
        try(Rig rig = new Rig(2))
        {
            rig.put(10, pattern(1137), 0);
            rig.clock.now = 10_000_000;
            rig.put(11, new byte[]{11}, 0);
            rig.clock.now = D;
            StepResult step = rig.put(12, pattern(1137), 0);
            assertEquals(List.of(11L), rig.sequences());
            assertEquals(1, step.admitted());
            assertEquals(List.of(12L), rig.pending());
            assertEquals(0, rig.count(Reason.REASSEMBLY_OVERFLOW));
        }
    }


    @Test
    void F11_newLowerSequenceIsInstalledBeforeDrainAfterEviction()
    {
        try(Rig rig = new Rig(2))
        {
            byte[] bytes = pattern(1137);
            rig.put(20, bytes, 0);
            rig.clock.now = 1;
            rig.put(21, new byte[]{21}, 0);
            rig.clock.now = 2;
            rig.put(19, bytes, 0);
            assertTrue(rig.frames.isEmpty());
            assertEquals(List.of(19L, 21L), rig.pending());
            rig.put(19, bytes, 1);
            assertEquals(List.of(19L, 21L), rig.sequences());
        }
    }


    @Test
    void F12_floodIsBoundedAtCapacityOneAndEight()
    {
        for(int capacity : new int[]{1, 8})
        {
            try(Rig rig = new Rig(capacity))
            {
                byte[] bytes = pattern(1137);
                for(int sequence = 0; sequence < 2000; sequence++)
                {
                    rig.put(sequence, bytes, 0);
                    rig.bounds();
                    assertTrue(rig.assembler.snapshot().terminalEntries() <= 512);
                    assertTrue(rig.assembler.snapshot().reservedBytes() <= capacity * 1137L);
                }
                assertEquals(capacity, rig.assembler.snapshot().assemblies());
                assertEquals(2000 - capacity, rig.count(Reason.REASSEMBLY_OVERFLOW));
            }
        }
    }


    @Test
    void F12_eightMaximumBuffersRespectPayloadReservation()
    {
        try(Rig rig = new Rig(8))
        {
            byte[] first = new byte[1136];
            for(int sequence = 0; sequence < 8; sequence++)
            {
                rig.assembler.accept(rig.handle,
                        new StreamPacket(STREAM, EPOCH, sequence, 0, 2_097_152, 0, 1847, first));
                rig.bounds();
            }
            assertEquals(16_777_216, rig.assembler.snapshot().reservedBytes());
        }
    }


    @Test
    void F13_terminalWindowDoesNotAliasZeroWith512()
    {
        try(Rig rig = new Rig(8))
        {
            byte[] bytes = pattern(1137);
            rig.put(0, bytes, 0);
            rig.clock.now = D;
            rig.tick();
            rig.put(511, bytes, 0);
            assertEquals(0, rig.assembler.snapshot().lower().orElseThrow());
            assertEquals(Reason.FINALIZED, rig.put(0, bytes, 0).reason());
            assertEquals(Disposition.ACCEPTED, rig.put(512, bytes, 0).disposition());
            assertEquals(1, rig.assembler.snapshot().lower().orElseThrow());
            assertEquals(Reason.STALE_SEQUENCE, rig.put(0, bytes, 1).reason());
            assertEquals(List.of(511L, 512L), rig.pending());
        }
    }


    @Test
    void F13_hugeJumpAndLowerBoundaryAtMaxRemainFinite()
    {
        try(Rig rig = new Rig(8))
        {
            byte[] bytes = pattern(1137);
            rig.put(1, bytes, 0);
            rig.assembler.accept(rig.handle, packet(STREAM, EPOCH, Long.MAX_VALUE, 0, bytes, 0));
            long lower = Long.MAX_VALUE - 511;
            assertEquals(lower, rig.assembler.snapshot().lower().orElseThrow());
            assertEquals(1, rig.count(Reason.WINDOW_ADVANCED));
            assertEquals(Disposition.ACCEPTED,
                    rig.assembler.accept(rig.handle, packet(STREAM, EPOCH, lower, 0, bytes, 0)).disposition());
            assertEquals(Reason.STALE_SEQUENCE,
                    rig.assembler.accept(rig.handle, packet(STREAM, EPOCH, lower - 1, 0, bytes, 0)).reason());
            assertEquals(2, rig.assembler.snapshot().assemblies());
        }
    }



    //* === Contextos e Imutabilidade === *

    @Test
    void F14_wrongStreamAndEpochCannotMoveHorizonOrReserve()
    {
        try(Rig rig = new Rig(1))
        {
            rig.put(1, pattern(1137), 0);
            assertEquals(Reason.WRONG_STREAM, rig.assembler.accept(rig.handle,
                    packet(OTHER, EPOCH, Long.MAX_VALUE, 0, new byte[]{1}, 0)).reason());
            assertEquals(Reason.WRONG_EPOCH, rig.assembler.accept(rig.handle,
                    packet(STREAM, NEXT_EPOCH, Long.MAX_VALUE, 0, new byte[]{1}, 0)).reason());
            assertEquals(1, rig.assembler.snapshot().high().orElseThrow());
            assertEquals(List.of(1L), rig.pending());
            assertEquals(0, rig.count(Reason.REASSEMBLY_OVERFLOW));
        }
    }


    @Test
    void F15_twoStreamsOfSameEpochKeepIndependentWindows()
    {
        try(Rig first = new Rig(1); Rig second = new Rig(OTHER, 1))
        {
            byte[] a = pattern(1137);
            byte[] b = pattern(1138);
            b[0] ^= 7;
            first.put(2, a, 0);
            second.put(2, b, 0);
            first.put(3, a, 0);
            assertEquals(List.of(2L), second.pending());
            second.put(2, b, 1);
            assertArrayEquals(b, second.frames.getFirst().bytes());
            assertTrue(first.frames.isEmpty());
            assertEquals(0, second.count(Reason.REASSEMBLY_OVERFLOW));
        }
    }


    @Test
    void F16_onlyTrustedEpochInstallationResetsOldBuffersAndHorizon()
    {
        try(Rig rig = new Rig(8))
        {
            rig.put(20, pattern(1137), 0);
            ContextHandle old = rig.handle;
            rig.handle = rig.assembler.installContext(1, NEXT_EPOCH).handle().orElseThrow();
            Snapshot before = rig.assembler.snapshot();
            int reads = rig.clock.reads;
            assertEquals(Reason.STALE_CONTEXT, rig.assembler.advanceTime(old).reason());
            assertEquals(Reason.STALE_CONTEXT, rig.assembler.accept(old, null).reason());
            assertSame(before, rig.assembler.snapshot());
            assertEquals(reads, rig.clock.reads);
            assertEquals(0, before.reservedBytes());
            assertTrue(before.high().isEmpty());
            assertEquals(Reason.WRONG_EPOCH, rig.put(21, new byte[]{2}, 0).reason());
            rig.assembler.accept(rig.handle, packet(STREAM, NEXT_EPOCH, 0, 0, new byte[]{7}, 0));
            assertEquals(List.of(0L), rig.sequences());
        }
    }


    @Test
    void F17_sameEpochRebindAndRevocationPreserveFinalizations()
    {
        try(Rig rig = new Rig(8); Rig foreign = new Rig(8))
        {
            rig.put(10, pattern(1137), 0);
            ContextHandle old = rig.handle;
            rig.handle = rig.assembler.installContext(1, EPOCH).handle().orElseThrow();
            assertNotSame(old, rig.handle);
            assertEquals(Reason.FINALIZED, rig.put(10, pattern(1137), 1).reason());
            rig.put(20, pattern(1137), 0);
            rig.clock.now = D;
            Snapshot before = rig.assembler.snapshot();
            int reads = rig.clock.reads;
            assertEquals(Reason.STALE_CONTEXT, rig.assembler.advanceTime(old).reason());
            assertEquals(ContextStatus.STALE, rig.assembler.revoke(old).status());
            assertEquals(Reason.STALE_CONTEXT, rig.assembler.advanceTime(foreign.handle).reason());
            assertEquals(ContextStatus.STALE, rig.assembler.installContext(0, NEXT_EPOCH).status());
            assertThrows(IllegalArgumentException.class, () -> rig.assembler.installContext(1, NEXT_EPOCH));
            assertSame(before, rig.assembler.snapshot());
            assertEquals(reads, rig.clock.reads);
            assertEquals(ContextStatus.UNCHANGED, rig.assembler.installContext(1, EPOCH).status());
            assertEquals(ContextStatus.REVOKED, rig.assembler.revoke(rig.handle).status());
            assertEquals(ContextStatus.STALE, rig.assembler.installContext(1, EPOCH).status());
            rig.handle = rig.assembler.installContext(2, EPOCH).handle().orElseThrow();
            assertEquals(Reason.FINALIZED, rig.put(20, pattern(1137), 1).reason());
            rig.put(21, new byte[]{1}, 0);
            assertEquals(List.of(21L), rig.sequences());
        }
    }


    @Test
    void F17_maxControlRevisionNeverWrapsAfterRevoke()
    {
        try(Rig rig = new Rig(8))
        {
            rig.handle = rig.assembler.installContext(Long.MAX_VALUE, EPOCH).handle().orElseThrow();
            assertSame(rig.handle, rig.assembler.installContext(Long.MAX_VALUE, EPOCH).handle().orElseThrow());
            rig.assembler.revoke(rig.handle);
            assertEquals(ContextStatus.STALE, rig.assembler.installContext(Long.MAX_VALUE, EPOCH).status());
            assertEquals(ContextStatus.STALE, rig.assembler.installContext(0, NEXT_EPOCH).status());
            assertThrows(IllegalArgumentException.class, () -> rig.assembler.installContext(-1, EPOCH));
            assertEquals(Phase.INACTIVE, rig.assembler.snapshot().phase());
        }
    }


    @Test
    void F17_sameEpochRebindPreservesOfferedWatermark()
    {
        try(Rig rig = new Rig(8))
        {
            rig.put(100, new byte[]{1}, 0);
            rig.handle = rig.assembler.installContext(1, EPOCH).handle().orElseThrow();
            assertEquals(Reason.ALREADY_OFFERED, rig.put(100, new byte[]{1}, 0).reason());
            assertEquals(Reason.ALREADY_OFFERED, rig.put(99, new byte[]{2}, 0).reason());
            assertEquals(100, rig.assembler.snapshot().high().orElseThrow());
            assertEquals(List.of(100L), rig.sequences());
        }
    }


    @Test
    void F18_inputOutputAndSnapshotsDoNotExposeMutableBuffers()
    {
        try(Rig rig = new Rig(8))
        {
            byte[] expected = pattern(1137);
            StreamPacket first = packet(STREAM, EPOCH, 1, 10, expected, 0);
            expected[0] ^= 1;
            first.payload()[0] = 0;
            rig.assembler.accept(rig.handle, first);
            Snapshot snapshot = rig.assembler.snapshot();
            assertThrows(UnsupportedOperationException.class, () -> snapshot.frames().clear());
            assertThrows(UnsupportedOperationException.class, () -> snapshot.metrics().reasons().clear());
            expected[0] ^= 1;
            rig.put(1, expected, 1);
            Frame frame = rig.frames.getFirst();
            frame.bytes()[0] ^= 1;
            rig.assembler.close();
            assertArrayEquals(expected, frame.bytes());
            assertEquals(1137, snapshot.reservedBytes());
        }
    }



    //* === Saída e Falhas === *

    @Test
    void F19_refusalFinalizesAndDoesNotRetry()
    {
        try(Rig rig = new Rig(8))
        {
            rig.onOffer = frame -> OfferResult.REFUSED;
            StepResult result = rig.put(0, new byte[]{42}, 0);
            assertEquals(1, result.refused());
            assertEquals(Reason.ALREADY_OFFERED, rig.put(0, new byte[]{42}, 0).reason());
            rig.tick();
            assertEquals(1, rig.frames.size());
            assertEquals(1, rig.count(Reason.OUTPUT_REFUSED));
            assertEquals(0, rig.assembler.snapshot().metrics().admitted());
        }
    }


    @Test
    void F19_runtimeAndErrorKeepPrimaryAndReleaseRemainingBuffers()
    {
        for(Throwable failure : List.of(new IllegalStateException("sink runtime"), new AssertionError("sink error")))
        {
            try(Rig rig = new Rig(8))
            {
                rig.put(10, pattern(1137), 0);
                rig.put(11, new byte[]{11}, 0);
                rig.onOffer = frame -> { throw unchecked(failure); };
                Throwable thrown = assertThrows(failure.getClass(), () -> rig.put(10, pattern(1137), 1));
                assertSame(failure, thrown);
                assertSame(failure, rig.assembler.failure().orElseThrow());
                assertEquals(Phase.FAILED, rig.assembler.snapshot().phase());
                assertEquals(0, rig.assembler.snapshot().reservedBytes());
                assertEquals(1, rig.assembler.snapshot().metrics().outputFailures());
                assertEquals(Reason.FAILED, rig.put(12, new byte[]{12}, 0).reason());
                assertDoesNotThrow(rig.assembler::close);
                assertSame(failure, rig.assembler.failure().orElseThrow());
                assertEquals(0, failure.getSuppressed().length);
            }
        }
    }


    @Test
    void F19_swallowedMutationReentryPoisonsOuterDrain()
    {
        try(Rig rig = new Rig(8))
        {
            rig.put(10, pattern(1137), 0);
            rig.put(11, new byte[]{11}, 0);
            AtomicReference<Throwable> nested = new AtomicReference<>();
            rig.onOffer = frame ->
            {
                assertEquals(10, rig.assembler.snapshot().lastOffered().orElseThrow());
                assertEquals(1, rig.assembler.snapshot().metrics().attempts());
                nested.set(assertThrows(IllegalStateException.class, () -> rig.assembler.advanceTime(rig.handle)));
                return OfferResult.ADMITTED;
            };
            assertSame(nestedOrThrow(rig, nested), rig.assembler.failure().orElseThrow());
            assertEquals(List.of(10L), rig.sequences());
            assertEquals(1, rig.assembler.snapshot().metrics().admitted());
            assertEquals(Phase.FAILED, rig.assembler.snapshot().phase());
            assertEquals(0, rig.assembler.snapshot().reservedBytes());
        }
    }


    @Test
    void F19_primaryReentrySurvivesSecondarySinkErrorWithoutAutosuppression()
    {
        try(Rig rig = new Rig(8))
        {
            AssertionError secondary = new AssertionError("secondary");
            AtomicReference<Throwable> nested = new AtomicReference<>();
            rig.onOffer = frame ->
            {
                nested.set(assertThrows(IllegalStateException.class, rig.assembler::close));
                throw secondary;
            };
            Throwable thrown = assertThrows(IllegalStateException.class, () -> rig.put(0, new byte[]{1}, 0));
            assertSame(nested.get(), thrown);
            assertSame(secondary, rig.assembler.secondaryFailure().orElseThrow());
            assertEquals(0, thrown.getSuppressed().length);
        }
    }


    @Test
    void F19_nullSinkResultIsFailureNotAdmission()
    {
        try(Rig rig = new Rig(8))
        {
            rig.onOffer = frame -> null;
            assertThrows(NullPointerException.class, () -> rig.put(0, new byte[]{1}, 0));
            assertEquals(0, rig.assembler.snapshot().metrics().admitted());
            assertEquals(1, rig.assembler.snapshot().metrics().outputFailures());
            assertEquals(Phase.FAILED, rig.assembler.snapshot().phase());
        }
    }



    //* === Ciclo de Vida e Relógio === *

    @Test
    void F20_limitsMatchExistingConfigurationAndRejectUnsafeDurations()
    {
        RuntimeConfiguration.Video video = RuntimeConfiguration.defaults().video();
        assertEquals(Limits.defaults(), new Limits(video.reassemblyMaxFrames(), video.reassemblyDeadline()));
        assertEquals(2_147_483_647_000_000L, new Limits(1, Duration.ofMillis(Integer.MAX_VALUE)).deadline().toNanos());
        for(Duration invalid : List.of(Duration.ZERO, Duration.ofNanos(999_999), Duration.ofNanos(1_000_001),
                Duration.ofMillis(-1), Duration.ofMillis(2_147_483_648L), Duration.ofSeconds(Long.MAX_VALUE)))
        {
            assertThrows(IllegalArgumentException.class, () -> new Limits(8, invalid));
        }
        assertThrows(IllegalArgumentException.class, () -> new Limits(0, Duration.ofMillis(250)));
        assertThrows(IllegalArgumentException.class, () -> new Limits(9, Duration.ofMillis(250)));
    }


    @Test
    void F20_rawClockWrapDoesNotRenewDeadline()
    {
        try(Rig rig = new Rig(8))
        {
            rig.clock.now = Long.MAX_VALUE - 100_000_000;
            rig.put(1, pattern(1137), 0);
            Deadline deadline = rig.assembler.nextDeadline().orElseThrow();
            rig.clock.now += D - 1;
            rig.tick();
            assertTrue(rig.clock.now < 0);
            assertEquals(1, deadline.remainingNanos(rig.clock.now));
            assertEquals(1, rig.assembler.snapshot().assemblies());
            rig.clock.now++;
            rig.tick();
            assertEquals(0, rig.assembler.snapshot().reservedBytes());
            assertEquals(1, rig.count(Reason.FRAME_TIMEOUT));
        }
    }


    @Test
    void F20_queriesAndCloseDoNotReadClockAndClosedCallbacksAreInert()
    {
        try(Rig rig = new Rig(8))
        {
            assertTrue(rig.assembler.snapshot().observedAtNanos().isEmpty());
            rig.put(1, pattern(1137), 0);
            int reads = rig.clock.reads;
            rig.clock.onRead = () -> { throw new AssertionError("query or close read clock"); };
            rig.assembler.snapshot();
            rig.assembler.nextDeadline();
            rig.assembler.failure();
            rig.assembler.close();
            rig.assembler.close();
            assertEquals(Reason.CLOSED, rig.assembler.advanceTime(rig.handle).reason());
            assertEquals(Reason.CLOSED, rig.assembler.accept(rig.handle, null).reason());
            assertEquals(reads, rig.clock.reads);
            assertEquals(0, rig.assembler.snapshot().reservedBytes());
            assertTrue(rig.assembler.nextDeadline().isEmpty());
        }
    }


    @Test
    void F20_regressingClockFailsAndPreservesIdentity()
    {
        try(Rig rig = new Rig(8))
        {
            rig.put(1, pattern(1137), 0);
            rig.clock.now = -1;
            Throwable failure = assertThrows(IllegalStateException.class, rig::tick);
            assertSame(failure, rig.assembler.failure().orElseThrow());
            assertEquals(0, rig.assembler.snapshot().reservedBytes());
            assertDoesNotThrow(rig.assembler::close);
        }
    }


    @Test
    void F20_clockFailureAndSwallowedClockReentryAreNotHidden()
    {
        try(Rig rig = new Rig(8))
        {
            AssertionError error = new AssertionError("clock");
            rig.clock.onRead = () -> { throw error; };
            assertSame(error, assertThrows(AssertionError.class, () -> rig.put(0, new byte[]{1}, 0)));
            assertSame(error, rig.assembler.failure().orElseThrow());
        }
        try(Rig rig = new Rig(8))
        {
            AtomicReference<Throwable> nested = new AtomicReference<>();
            rig.clock.onRead = () -> nested.set(assertThrows(IllegalStateException.class,
                    () -> rig.assembler.revoke(rig.handle)));
            Throwable failure = assertThrows(IllegalStateException.class, () -> rig.put(0, new byte[]{1}, 0));
            assertSame(nested.get(), failure);
            assertTrue(rig.frames.isEmpty());
            assertEquals(0, rig.assembler.snapshot().reservedBytes());
        }
    }


    @Test
    void F20_callbackTimeAdvanceExpiresNextReadyBeforeOfferingIt()
    {
        try(Rig rig = new Rig(8))
        {
            rig.put(10, pattern(1137), 0);
            rig.put(11, new byte[]{11}, 0);
            rig.onOffer = frame ->
            {
                rig.clock.now = D;
                return OfferResult.ADMITTED;
            };
            rig.put(10, pattern(1137), 1);
            assertEquals(List.of(10L), rig.sequences());
            assertEquals(1, rig.count(Reason.ORDER_WAIT_EXPIRED));
        }
    }


    @Test
    void F20_newAdmissionUsesClockAfterMaintenanceSinkReturned()
    {
        try(Rig rig = new Rig(2))
        {
            rig.put(10, pattern(1137), 0);
            rig.clock.now = 10_000_000;
            rig.put(11, new byte[]{11}, 0);
            rig.onOffer = frame ->
            {
                rig.clock.now = 1_000_000_000;
                return OfferResult.ADMITTED;
            };
            rig.clock.now = D;
            rig.put(12, pattern(1137), 0);
            assertEquals(List.of(11L), rig.sequences());
            assertEquals(List.of(12L), rig.pending());
            assertEquals(1_000_000_000, rig.assembler.nextDeadline().orElseThrow().beganNanos());
            assertEquals(D, rig.assembler.nextDeadline().orElseThrow().remainingNanos(rig.clock.now));
        }
    }


    @Test
    void F20_overlappingCallerIsRejectedWithoutPoisoningOwner() throws Exception
    {
        try(Rig rig = new Rig(8))
        {
            CountDownLatch entered = new CountDownLatch(1);
            CountDownLatch release = new CountDownLatch(1);
            AtomicReference<Throwable> failure = new AtomicReference<>();
            rig.onOffer = frame ->
            {
                entered.countDown();
                try
                {
                    assertTrue(release.await(2, TimeUnit.SECONDS));

                }catch(InterruptedException interrupted){
                    throw new AssertionError(interrupted);
                }
                return OfferResult.ADMITTED;
            };
            Thread owner = Thread.ofPlatform().start(() ->
            {
                try
                {
                    rig.put(0, new byte[]{1}, 0);

                }catch(Throwable thrown){
                    failure.set(thrown);
                }
            });
            try
            {
                assertTrue(entered.await(2, TimeUnit.SECONDS));
                Snapshot before = rig.assembler.snapshot();
                assertThrows(IllegalStateException.class, rig::tick);
                assertSame(before, rig.assembler.snapshot());
                assertTrue(rig.assembler.failure().isEmpty());

            }finally{
                release.countDown();
                assertTrue(owner.join(Duration.ofSeconds(2)));
            }
            assertNull(failure.get());
            assertEquals(Phase.ACTIVE, rig.assembler.snapshot().phase());
        }
    }



    //* === Auxiliar === *

    private static Throwable nestedOrThrow(Rig rig, AtomicReference<Throwable> nested)
    {
        Throwable thrown = assertThrows(IllegalStateException.class, () -> rig.put(10, pattern(1137), 1));
        assertSame(nested.get(), thrown);
        return thrown;
    }


    private static RuntimeException unchecked(Throwable failure)
    {
        if(failure instanceof Error error)
            throw error;
        return (RuntimeException) failure;
    }


    private static byte[] pattern(int length)
    {
        byte[] bytes = new byte[length];
        for(int index = 0; index < length; index++)
        {
            bytes[index] = (byte) (index * 31 + 7);
        }
        return bytes;
    }


    private static StreamPacket packet(UUID stream, UUID epoch, long sequence, long time, byte[] frame, int index)
    {
        int count = (frame.length + 1135) / 1136;
        int start = index * 1136;
        byte[] payload = Arrays.copyOfRange(frame, start, Math.min(frame.length, start + 1136));
        return new StreamPacket(stream, epoch, sequence, time, frame.length, index, count, payload);
    }



    //* === Tipos Auxiliares === *

    private static final class Clock implements LongSupplier
    {
        //* === Atributos e Variáveis === *
        private long now;
        private int reads;
        private Runnable onRead = () -> { };



        //* === Lógica === *

        public long getAsLong()
        {
            reads++;
            onRead.run();
            return now;
        }
    }


    private static final class Rig implements AutoCloseable
    {
        //* === Atributos e Variáveis === *
        private final Clock clock = new Clock();
        private final UUID stream;
        private final int capacity;
        private final List<Frame> frames = new ArrayList<>();
        private final FrameAssembler assembler;
        private ContextHandle handle;
        private Function<Frame, OfferResult> onOffer = frame -> OfferResult.ADMITTED;



        //* === Construtores === *

        private Rig(int capacity)
        {
            this(STREAM, capacity);
        }


        private Rig(UUID stream, int capacity)
        {
            this.stream = stream;
            this.capacity = capacity;
            assembler = new FrameAssembler(stream, new Limits(capacity, Duration.ofMillis(250)), clock, frame ->
            {
                frames.add(frame);
                return onOffer.apply(frame);
            });
            handle = assembler.installContext(0, EPOCH).handle().orElseThrow();
        }



        //* === Lógica === *

        private StepResult put(long sequence, byte[] bytes, int index)
        {
            StepResult result = assembler.accept(handle, packet(stream, EPOCH, sequence, sequence * 10, bytes, index));
            assertTrue(result.attempts() <= capacity);
            bounds();
            return result;
        }


        private StepResult tick()
        {
            StepResult result = assembler.advanceTime(handle);
            assertTrue(result.attempts() <= capacity);
            bounds();
            return result;
        }


        private void bounds()
        {
            Snapshot view = assembler.snapshot();
            assertTrue(view.assemblies() <= capacity);
            assertTrue(view.reservedBytes() <= capacity * 2_097_152L);
            assertEquals(view.assemblies(), view.frames().size());
        }


        private long count(Reason reason)
        {
            return assembler.snapshot().metrics().reasons().get(reason);
        }


        private List<Long> sequences()
        {
            return frames.stream().map(Frame::frameSeq).toList();
        }


        private List<Long> pending()
        {
            return assembler.snapshot().frames().stream().map(AssemblyView::sequence).toList();
        }


        public void close()
        {
            assembler.close();
            assertEquals(0, assembler.snapshot().reservedBytes());
            assertEquals(0, assembler.snapshot().assemblies());
        }
    }
}
