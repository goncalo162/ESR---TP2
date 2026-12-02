package pt.uminho.esr.ott.app;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.Timeout;
import static org.junit.jupiter.api.Assertions.*;
import java.awt.image.BufferedImage;
import java.io.ByteArrayOutputStream;
import java.nio.file.Path;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ConcurrentLinkedQueue;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.atomic.AtomicLong;
import java.util.function.BooleanSupplier;
import javax.imageio.ImageIO;
import pt.uminho.esr.ott.config.*;
import pt.uminho.esr.ott.monitoring.*;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.function.Consumer;
import pt.uminho.esr.ott.streaming.StreamPacket;
import pt.uminho.esr.ott.client.StreamingClient;
import pt.uminho.esr.ott.overlay.*;
import pt.uminho.esr.ott.protocol.*;
import pt.uminho.esr.ott.routing.*;
import pt.uminho.esr.ott.server.StreamingServer;
import pt.uminho.esr.ott.streaming.StreamForwarder;
import pt.uminho.esr.ott.transport.Connection;

@Timeout(15)
class CatalogAuthorityDiagnostic
{
    public static void main(String[] args) throws Exception
    {
        try(var rig = new Rig(true, true, cause -> { }))
        {
            rig.confirmRemote();
            rig.emit(jpeg(48));
            rig.until(() -> rig.runtime.client().snapshot().presented() == 1);
            var grant = rig.router.snapshot().clientGrants().get(STREAM);
            var confirmation = rig.router.snapshot().forwarding().get(STREAM);
            dump("initial", rig, grant, confirmation);
            for(int cycle = 1; cycle <= 3; cycle++)
            {
                long before = rig.runtime.client().snapshot().presented();
                rig.withdrawParent(cycle * 2L);
                rig.until(() -> rig.runtime.client().snapshot().phase() == StreamingClient.Phase.UNAVAILABLE
                        && rig.runtime.assemblySnapshot().orElseThrow().context().isEmpty());
                assertSame(grant, rig.router.snapshot().clientGrants().get(STREAM));
                assertEquals(confirmation, rig.router.snapshot().forwarding().get(STREAM));
                assertTrue(grant.validAt(rig.router.snapshot(), rig.clock.get()));
                rig.emit(jpeg(64));
                dump("withdraw_valid_authority_" + cycle, rig, grant, confirmation);
                assertEquals(before, rig.runtime.client().snapshot().presented());
                rig.announceNextParent(cycle * 2L + 1);
                rig.until(() -> rig.runtime.client().snapshot().serverEpoch().isPresent());
                rig.emit(jpeg(96));
                rig.until(() -> rig.runtime.client().snapshot().presented() == before + 1);
                dump("new_announcement_" + cycle, rig, grant, confirmation);
            }
            assertEquals(1, rig.receipts.size());
            assertEquals(1, rig.messages.stream().filter(message -> message.type() == MessageType.ACTIVATE).count());
            rig.clock.set(Duration.ofSeconds(6).toNanos());
            rig.runtime.warmup(hosts -> { });
            rig.until(() -> rig.runtime.client().snapshot().phase() == StreamingClient.Phase.UNAVAILABLE);
            assertFalse(grant.validAt(rig.router.snapshot(), rig.clock.get()));
            dump("real_lease_expiry_positive_guard", rig, grant, confirmation);
        }
        throw new AssertionError("HEALTHY_CONTINUITY_NEGATIVE: catalog-only oscillation caused3 cuts while grant/confirmation/lease remained valid");
    }

    private static void dump(String step, Rig rig, RoutingService.ClientGrant grant, Route.Confirmation original)
    {
        var owner = rig.router.snapshot();
        var state = rig.runtime.client().snapshot();
        var confirmation = owner.forwarding().get(STREAM);
        var lease = confirmation.upstreamLease().orElseThrow();
        var context = rig.runtime.assemblySnapshot().orElseThrow().context();
        System.out.println("{\"step\":\"" + step + "\",\"clockNanos\":" + rig.clock.get()
                + ",\"catalogAvailable\":" + Optional.ofNullable(state.catalog().get(STREAM)).filter(entry -> entry.metric().isPresent()).isPresent()
                + ",\"ownerGrantIdentity\":" + System.identityHashCode(grant)
                + ",\"ownerGrantRevision\":" + grant.revision()
                + ",\"grantValid\":" + grant.validAt(owner, rig.clock.get())
                + ",\"confirmationUnchanged\":" + original.equals(confirmation)
                + ",\"leaseBeganNanos\":" + lease.beganNanos()
                + ",\"leaseRemainingNanos\":" + lease.remainingNanos(rig.clock.get())
                + ",\"contextRevision\":" + context.map(value -> Long.toString(value.revision())).orElse("null")
                + ",\"phase\":\"" + state.phase() + "\",\"presented\":" + state.presented()
                + ",\"lastPresented\":" + state.lastPresented()
                + ",\"consumer\":\"" + state.admitted().orElseThrow().consumerToken()
                + "\",\"epoch\":\"" + state.serverEpoch().map(Object::toString).orElse("NONE") + "\"}");
    }


    //* === Atributos e Variáveis === *
    private static final UUID STREAM = new UUID(1, 1);
    private static final UUID OTHER = new UUID(1, 2);
    private static final UUID EPOCH = new UUID(2, 1);



    //* === Oraculos === *

    @Test
    void I01_I03_admissionAndReleaseAreCommittedOnOwnerBeforeReceipt()
    {
        try(var rig = new Rig(false))
        {
            rig.bind();
            assertThrows(IllegalStateException.class, () -> rig.access.requestOnOwner(
                    command(RoutingService.ClientAction.SUBSCRIBE, STREAM, UUID.randomUUID(), 0)));
            var token = UUID.randomUUID();
            var subscribe = command(RoutingService.ClientAction.SUBSCRIBE, STREAM, token, 0);
            rig.owner.run(() -> rig.access.requestOnOwner(subscribe));
            assertEquals(RoutingService.ClientReplyKind.ADMITTED, rig.receipts.getLast().kind());
            assertTrue(rig.router.snapshot().forwarding().get(STREAM).localConsumers().contains(token));
            var release = command(RoutingService.ClientAction.RELEASE, STREAM, token, 0);
            rig.owner.run(() -> rig.access.requestOnOwner(release));
            assertEquals(release.operationId(), rig.receipts.getLast().operationId());
            assertEquals(RoutingService.ClientReplyKind.RELEASED, rig.receipts.getLast().kind());
            assertFalse(rig.router.snapshot().forwarding().containsKey(STREAM));
            assertTrue(rig.router.snapshot().clientGrants().isEmpty());
            assertTrue(rig.receiptWasCommitted);
        }
    }


    @Test
    void I04_duplicateAdmissionAndStaleReleasePreserveIntention()
    {
        try(var rig = new Rig(false))
        {
            rig.bind();
            var token = UUID.randomUUID();
            rig.owner.run(() -> rig.access.requestOnOwner(command(RoutingService.ClientAction.SUBSCRIBE, STREAM, token, 5)));
            var grant = rig.router.snapshot().clientGrants().get(STREAM);
            rig.owner.run(() -> rig.access.requestOnOwner(command(RoutingService.ClientAction.SUBSCRIBE, STREAM, token, 5)));
            assertSame(grant, rig.router.snapshot().clientGrants().get(STREAM));
            rig.owner.run(() -> rig.access.requestOnOwner(command(RoutingService.ClientAction.RELEASE, STREAM, token, 4)));
            assertEquals(RoutingService.ClientReplyKind.REFUSED, rig.receipts.getLast().kind());
            assertSame(grant, rig.router.snapshot().clientGrants().get(STREAM));
        }
    }


    @Test
    void I05_snapshotPreviousConstructorsRemainCompatible()
    {
        var empty = RoutingService.emptySnapshot();
        assertTrue(new RoutingService.Snapshot(0, empty.catalog(), Map.of(), empty.diagnostics()).clientGrants().isEmpty());
        assertTrue(new RoutingService.Snapshot(0, empty.catalog(), Map.of(), empty.diagnostics(), Map.of()).clientGrants().isEmpty());
        assertTrue(new RoutingService.Snapshot(0, empty.catalog(), Map.of(), empty.diagnostics(), Map.of(), Map.of()).clientGrants().isEmpty());
    }


    @Test
    void I06_I10_capturedEnvelopeIsImmutableAndDecodedByRealPresenter() throws Exception
    {
        try(var rig = new Rig(true))
        {
            rig.play();
            byte[] jpeg = jpeg(48);
            rig.emit(jpeg);
            rig.until(() -> rig.runtime.client().snapshot().presented() > 0);
            var envelope = rig.envelopes.getFirst();
            var grant = envelope.grant();
            byte[] copy = envelope.bytes();
            byte old = copy[0];
            copy[0] ^= 0x7f;
            assertEquals(old, envelope.bytes()[0]);
            assertTrue(grant.validAt(rig.router.snapshot(), rig.clock.get()));
            assertThrows(UnsupportedOperationException.class, () -> rig.router.snapshot().clientGrants().clear());
            assertThrows(UnsupportedOperationException.class, () -> rig.router.snapshot().forwarding().clear());
            assertEquals(StreamingClient.Phase.PLAYING, rig.runtime.client().snapshot().phase());
            assertTrue(rig.runtime.status().contains("graphical=false"));
        }
    }


    @Test
    void I08_oldGrantDoesNotAcquireNewSelectionWithSameStreamAndEpoch() throws Exception
    {
        try(var rig = new Rig(true))
        {
            rig.play();
            rig.emit(jpeg(32));
            rig.until(() -> !rig.envelopes.isEmpty());
            var old = rig.envelopes.getFirst();
            rig.runtime.client().stop();
            rig.until(() -> rig.runtime.client().snapshot().admitted().isEmpty());
            rig.until(() -> rig.runtime.client().play(STREAM));
            rig.until(() -> rig.runtime.client().snapshot().admitted().isPresent());
            var current = rig.router.snapshot().clientGrants().get(STREAM);
            assertNotNull(current);
            assertNotSame(old.grant(), current);
            assertFalse(rig.runtime.deliver(old));
            assertEquals(EPOCH, current.serverEpoch());
        }
    }


    @Test
    void I13_headlessDoesNotClaimGuiAndStopRemovesActualReference()
    {
        try(var rig = new Rig(true))
        {
            rig.play();
            assertFalse(rig.runtime.graphical());
            rig.runtime.client().stop();
            rig.until(() -> rig.runtime.client().snapshot().admitted().isEmpty());
            assertTrue(rig.router.snapshot().clientGrants().isEmpty());
            assertFalse(rig.router.snapshot().forwarding().containsKey(STREAM));
        }
    }


    @Test
    void I14_unknownStreamIsRefusedWithoutIntentionOrGrant()
    {
        try(var rig = new Rig(false))
        {
            rig.bind();
            rig.owner.run(() -> rig.access.requestOnOwner(command(RoutingService.ClientAction.SUBSCRIBE,
                    UUID.randomUUID(), UUID.randomUUID(), 0)));
            assertEquals(RoutingService.ClientReplyKind.REFUSED, rig.receipts.getLast().kind());
            assertTrue(rig.router.snapshot().forwarding().isEmpty());
            assertTrue(rig.router.snapshot().clientGrants().isEmpty());
        }
    }


    @Test
    void I19_releasePreservesAnotherConsumerAndStream()
    {
        try(var rig = new Rig(false))
        {
            var other = rig.router.requestSubscription(STREAM, UUID.randomUUID());
            rig.owner.drain();
            assertEquals(RoutingService.SubscriptionState.SUCCESS, other.result().orElseThrow().state());
            rig.bind();
            var token = UUID.randomUUID();
            rig.owner.run(() -> rig.access.requestOnOwner(command(RoutingService.ClientAction.SUBSCRIBE, STREAM, token, 0)));
            assertEquals(2, rig.router.snapshot().forwarding().get(STREAM).localConsumers().size());
            rig.owner.run(() -> rig.access.requestOnOwner(command(RoutingService.ClientAction.RELEASE, STREAM, token, 0)));
            assertEquals(1, rig.router.snapshot().forwarding().get(STREAM).localConsumers().size());
            assertFalse(rig.router.snapshot().forwarding().get(STREAM).localConsumers().contains(token));
            assertTrue(rig.router.snapshot().catalog().entries().containsKey(OTHER));
        }
    }


    @Test
    void I24_shutdownWaitsForReleaseAndTerminatesBothPhysicalWorkers()
    {
        try(var rig = new Rig(true))
        {
            rig.play();
            rig.runtime.requestShutdown();
            rig.until(() -> rig.runtime.client().snapshot().admitted().isEmpty());
            assertTrue(rig.runtime.awaitTermination(Duration.ofSeconds(2)));
            assertTrue(rig.runtime.client().snapshot().workerTerminated());
            assertTrue(rig.runtime.client().snapshot().viewClosed());
            assertTrue(rig.router.snapshot().forwarding().isEmpty());
            assertTrue(rig.runtime.failure().isEmpty());
        }
    }



    @Test
    void I02_admissionDoesNotAuthorizeBeforeUpstreamAck()
    {
        try(var rig = new Rig(false, true, cause -> { }))
        {
            rig.announceParent();
            rig.bind();
            rig.owner.run(() -> rig.access.requestOnOwner(command(RoutingService.ClientAction.SUBSCRIBE,
                    STREAM, UUID.randomUUID(), 0)));
            assertEquals(RoutingService.ClientReplyKind.ADMITTED, rig.receipts.getLast().kind());
            assertTrue(rig.messages.stream().anyMatch(message -> message.type() == MessageType.ACTIVATE));
            assertTrue(rig.router.snapshot().forwarding().isEmpty());
            assertTrue(rig.router.snapshot().clientGrants().isEmpty());
        }
    }


    @Test
    void I07_expirationWithoutDatagramsAndSameEpochWatermark() throws Exception
    {
        try(var rig = new Rig(true))
        {
            rig.play();
            rig.captureOnly = true;
            rig.emit(jpeg(256));
            rig.until(() -> rig.envelopes.size() > 2);
            var first = rig.envelopes.getFirst();
            assertTrue(rig.runtime.deliver(first));
            rig.until(() -> rig.runtime.assemblySnapshot().map(state -> state.assemblies() == 1).orElse(false));
            rig.clock.set(Duration.ofMillis(250).toNanos());
            rig.runtime.warmup(hosts -> { });
            rig.until(() -> rig.runtime.assemblySnapshot().map(state -> state.assemblies() == 0).orElse(false));
            assertEquals(0, rig.runtime.client().snapshot().accepted());
            assertFalse(rig.runtime.assemblySnapshot().orElseThrow().frames().stream().anyMatch(frame -> frame.ready()));
            rig.runtime.client().stop();
            rig.until(() -> rig.runtime.client().snapshot().admitted().isEmpty());
            assertTrue(rig.runtime.client().play(STREAM));
            rig.until(() -> rig.runtime.client().snapshot().admitted().isPresent());
            rig.until(() -> rig.runtime.assemblySnapshot().orElseThrow().context().isPresent());
            assertEquals(0, rig.runtime.assemblySnapshot().orElseThrow().high().orElseThrow());
            assertFalse(rig.runtime.deliver(first));
        }
    }


    @Test
    void I11_I12_boundedQueueAndStopDoNotWaitForDataDrain() throws Exception
    {
        try(var rig = new Rig(true))
        {
            rig.play();
            rig.captureOnly = true;
            rig.emit(jpeg(48));
            rig.until(() -> !rig.envelopes.isEmpty());
            var entered = new CountDownLatch(1);
            var release = new CountDownLatch(1);
            rig.clock.set(Duration.ofMillis(100).toNanos());
            rig.runtime.warmup(hosts ->
            {
                entered.countDown();
                try
                {
                    assertTrue(release.await(3, TimeUnit.SECONDS));
                }
                catch(InterruptedException problem)
                {
                    throw new IllegalStateException(problem);
                }
            });
            assertTrue(entered.await(2, TimeUnit.SECONDS));
            try
            {
                for(int i = 0; i < 256; i++)
                {
                    assertTrue(rig.runtime.deliver(rig.envelopes.getFirst()));
                }
                assertFalse(rig.runtime.deliver(rig.envelopes.getFirst()));
                rig.runtime.client().stop();
                assertTrue(rig.runtime.client().snapshot().selection().isEmpty());
                assertFalse(rig.runtime.deliver(rig.envelopes.getFirst()));
            }
            finally
            {
                rig.runtime.warmup(hosts -> { });
                release.countDown();
            }
            rig.until(() -> rig.runtime.client().snapshot().admitted().isEmpty());
            assertTrue(rig.router.snapshot().clientGrants().isEmpty());
        }
    }


    @Test
    void I15_fatalCleanupCallbackCannotHidePrimaryOrSecondary()
    {
        var primary = new IllegalStateException("controlled warmup failure");
        var secondary = new AssertionError("controlled fatal callback failure");
        try(var rig = new Rig(true, false, cause -> { throw secondary; }))
        {
            rig.runtime.warmup(hosts -> { throw primary; });
            rig.until(() -> rig.runtime.failure().isPresent());
            assertSame(primary, rig.runtime.failure().orElseThrow());
            rig.until(() -> rig.runtime.secondaryFailure().isPresent());
            assertSame(secondary, rig.runtime.secondaryFailure().orElseThrow());
        }
    }



    @Test
    void I06_ownerRevocationRejectsCapturedDataBeforeNotificationIsConsumed() throws Exception
    {
        try(var rig = new Rig(true))
        {
            rig.play();
            rig.captureOnly = true;
            rig.emit(jpeg(48));
            rig.until(() -> !rig.envelopes.isEmpty());
            var old = rig.envelopes.getFirst();
            rig.holdProjection = true;
            rig.owner.run(() -> rig.router.setLocalAvailable(STREAM, false));
            assertTrue(rig.router.snapshot().clientGrants().isEmpty());
            assertFalse(rig.runtime.deliver(old));
        }
    }


    @Test
    void I07_readyAndIncompleteFramesExpireWithoutAnotherDatagram() throws Exception
    {
        try(var rig = new Rig(true))
        {
            rig.play();
            rig.captureOnly = true;
            rig.emit(jpeg(256));
            rig.until(() -> !rig.envelopes.isEmpty());
            rig.emit(jpeg(48));
            rig.until(() -> rig.envelopes.stream().anyMatch(envelope ->
            {
                try
                {
                    var packet = StreamPacket.decode(envelope.bytes());
                    return packet.frameSeq() == 1 && packet.fragmentIndex() == packet.fragmentCount() - 1;
                }
                catch(Exception invalid)
                {
                    throw new AssertionError(invalid);
                }
            }));
            assertTrue(rig.runtime.deliver(rig.envelopes.getFirst()));
            for(var envelope : rig.envelopes)
            {
                if(StreamPacket.decode(envelope.bytes()).frameSeq() == 1)
                    assertTrue(rig.runtime.deliver(envelope));
            }
            rig.until(() -> rig.runtime.assemblySnapshot().map(state -> state.ready() == 1).orElse(false));
            assertEquals(0, rig.runtime.client().snapshot().accepted());
            rig.clock.set(Duration.ofMillis(250).toNanos());
            rig.runtime.warmup(hosts -> { });
            rig.until(() -> rig.runtime.assemblySnapshot().orElseThrow().assemblies() == 0);
            assertEquals(0, rig.runtime.client().snapshot().accepted());
            assertEquals(2, rig.runtime.assemblySnapshot().orElseThrow().terminalEntries());
        }
    }


    @Test
    void I14_ownerRejectionDoesNotFabricateReleaseBeforeCleanup()
    {
        try(var rig = new Rig(true))
        {
            rig.play();
            rig.owner.reject = true;
            rig.runtime.client().stop();
            rig.until(() -> rig.runtime.failure().isPresent());
            rig.until(() -> rig.runtime.client().snapshot().admitted().isEmpty());
            assertTrue(rig.router.snapshot().clientGrants().isEmpty());
            assertEquals(RoutingService.Phase.STOPPED, rig.router.snapshot().diagnostics().phase());
            assertTrue(rig.runtime.client().snapshot().selection().isEmpty());
        }
    }


    @Test
    void I15_runtimeSecondaryIsAlsoPreserved()
    {
        var primary = new AssertionError("controlled coordinator failure");
        var secondary = new IllegalArgumentException("controlled cleanup callback failure");
        try(var rig = new Rig(true, false, cause -> { throw secondary; }))
        {
            rig.runtime.warmup(hosts -> { throw primary; });
            rig.until(() -> rig.runtime.failure().isPresent());
            assertSame(primary, rig.runtime.failure().orElseThrow());
            rig.until(() -> rig.runtime.secondaryFailure().isPresent());
            assertSame(secondary, rig.runtime.secondaryFailure().orElseThrow());
        }
    }



    @Test
    void I07_catalogWithdrawalAndNewAnnouncementRecoverWithTheSameGrant() throws Exception
    {
        try(var rig = new Rig(true, true, cause -> { }))
        {
            rig.confirmRemote();
            rig.emit(jpeg(48));
            rig.until(() -> rig.runtime.client().snapshot().presented() == 1);
            var selection = rig.runtime.client().snapshot().selection().orElseThrow();
            var grant = rig.router.snapshot().clientGrants().get(STREAM);
            var oldContext = rig.runtime.assemblySnapshot().orElseThrow().context().orElseThrow();
            var oldEnvelope = rig.envelopes.getFirst();
            rig.withdrawParent(2);
            rig.until(() -> rig.runtime.client().snapshot().phase() == StreamingClient.Phase.UNAVAILABLE);
            assertSame(grant, rig.router.snapshot().clientGrants().get(STREAM));
            assertTrue(grant.validAt(rig.router.snapshot(), rig.clock.get()));
            assertEquals(selection, rig.runtime.client().snapshot().admitted().orElseThrow());
            assertEquals(1, rig.receipts.size(), "Withdrawal must not withdraw the admitted intention");
            rig.announceNextParent(3);
            rig.until(() -> Optional.ofNullable(rig.runtime.client().snapshot().catalog().get(STREAM))
                    .filter(entry -> entry.metric().isPresent()).isPresent());
            rig.emit(jpeg(64));
            rig.until(() -> rig.runtime.client().snapshot().presented() == 2);
            var restored = rig.runtime.client().snapshot();
            var assembly = rig.runtime.assemblySnapshot().orElseThrow();
            assertEquals(StreamingClient.Phase.PLAYING, restored.phase());
            assertEquals(selection, restored.selection().orElseThrow());
            assertEquals(selection, restored.admitted().orElseThrow());
            assertEquals(EPOCH, restored.serverEpoch().orElseThrow());
            assertEquals(1, restored.lastPresented());
            assertTrue(assembly.context().orElseThrow().revision() > oldContext.revision());
            assertEquals(1, assembly.high().orElseThrow());
            assertEquals(1, assembly.lastOffered().orElseThrow());
            assertSame(grant, rig.router.snapshot().clientGrants().get(STREAM));
            rig.owner.run(() -> rig.router.onNeighborEvent(new NeighborManager.Received(rig.parent, rig.initialAck)));
            assertTrue(rig.runtime.deliver(oldEnvelope));
            rig.until(() -> rig.runtime.assemblySnapshot().orElseThrow().metrics().rejectedPackets() > 0);
            assertEquals(2, rig.runtime.client().snapshot().presented());
            assertEquals(1, rig.runtime.client().snapshot().lastPresented());
            rig.emit(jpeg(96));
            rig.until(() -> rig.runtime.client().snapshot().presented() == 3);
            assertSame(grant, rig.router.snapshot().clientGrants().get(STREAM));
            assertEquals(selection, rig.runtime.client().snapshot().selection().orElseThrow());
            assertEquals(1, rig.receipts.size(), "No second admission, release or human Play");
            assertEquals(1, rig.messages.stream().filter(message -> message.type() == MessageType.ACTIVATE).count());
            assertEquals(0, rig.messages.stream().filter(message -> message.type() == MessageType.SUBSCRIPTION_RENEW).count());
        }
    }


    @Test
    void I07_queuedUiFromWithdrawnContextCannotPresentAnOldFrameAfterRecovery() throws Exception
    {
        try(var rig = new Rig(true, true, cause -> { }))
        {
            rig.confirmRemote();
            rig.emit(jpeg(48));
            rig.until(() -> rig.runtime.client().snapshot().presented() == 1);
            var entered = new CountDownLatch(1);
            var release = new CountDownLatch(1);
            javax.swing.SwingUtilities.invokeLater(() ->
            {
                entered.countDown();
                try
                {
                    release.await();
                }
                catch(InterruptedException problem)
                {
                    Thread.currentThread().interrupt();
                }
            });
            try
            {
                assertTrue(entered.await(2, TimeUnit.SECONDS));
                rig.emit(jpeg(64));
                rig.until(() -> rig.runtime.client().snapshot().readyImages() == 1);
                rig.withdrawParent(2);
                rig.until(() -> rig.runtime.client().snapshot().phase() == StreamingClient.Phase.UNAVAILABLE);
                assertEquals(0, rig.runtime.client().snapshot().readyImages());
                rig.announceNextParent(3);
                rig.until(() -> rig.runtime.client().snapshot().serverEpoch().isPresent());
                rig.emit(jpeg(96));
                rig.until(() -> rig.runtime.client().snapshot().readyImages() == 1);
            }
            finally
            {
                release.countDown();
            }
            rig.until(() -> rig.runtime.client().snapshot().presented() == 2);
            assertEquals(2, rig.runtime.client().snapshot().lastPresented(), "Old queued image sequence1 must never be shown");
            assertEquals(2, rig.runtime.assemblySnapshot().orElseThrow().lastOffered().orElseThrow());
            assertEquals(1, rig.receipts.size());
            assertEquals(1, rig.messages.stream().filter(message -> message.type() == MessageType.ACTIVATE).count());
            assertTrue(rig.runtime.failure().isEmpty());
        }
    }


    @Test
    void I07_newAvailableCatalogDoesNotRebindALiveContext() throws Exception
    {
        try(var rig = new Rig(true, true, cause -> { }))
        {
            rig.confirmRemote();
            rig.emit(jpeg(48));
            rig.until(() -> rig.runtime.client().snapshot().presented() == 1);
            var original = rig.runtime.assemblySnapshot().orElseThrow().context().orElseThrow();
            var grant = rig.router.snapshot().clientGrants().get(STREAM);
            rig.announceNextParent(2);
            rig.emit(jpeg(64));
            rig.until(() -> rig.runtime.client().snapshot().presented() == 2);
            assertSame(original, rig.runtime.assemblySnapshot().orElseThrow().context().orElseThrow());
            assertSame(grant, rig.router.snapshot().clientGrants().get(STREAM));
            assertEquals(1, rig.receipts.size());
            assertEquals(1, rig.messages.stream().filter(message -> message.type() == MessageType.ACTIVATE).count());
        }
    }


    @Test
    void I07_grantExpiresWithoutOwnerPublicationOrNewTraffic()
    {
        try(var rig = new Rig(true, true, cause -> { }))
        {
            rig.announceParent();
            rig.until(() -> rig.runtime.client().snapshot().catalog().containsKey(STREAM));
            assertTrue(rig.runtime.client().play(STREAM));
            rig.until(() -> rig.runtime.client().snapshot().admitted().isPresent());
            var request = rig.messages.stream().filter(message -> message.type() == MessageType.ACTIVATE).toList().getLast();
            var activation = (ControlMessage.Activation)request.payload();
            rig.owner.run(() -> rig.router.onNeighborEvent(new NeighborManager.Received(rig.parent,
                    new ControlMessage(MessageType.ACTIVATE_ACK, request.requestId(), "S", EPOCH,
                            new ControlMessage.ActivationAck(STREAM, EPOCH, activation.subscriptionId(), activation.revision(), 6000)))));
            rig.until(() -> rig.runtime.assemblySnapshot().map(state -> state.context().isPresent()).orElse(false));
            var grant = rig.router.snapshot().clientGrants().get(STREAM);
            assertNotNull(grant);
            rig.clock.set(Duration.ofSeconds(6).toNanos());
            rig.runtime.warmup(hosts -> { });
            rig.until(() -> rig.runtime.client().snapshot().phase() == StreamingClient.Phase.UNAVAILABLE);
            assertSame(grant, rig.router.snapshot().clientGrants().get(STREAM), "No owner timer/publication was driven");
            assertFalse(grant.validAt(rig.router.snapshot(), rig.clock.get()));
            assertTrue(rig.runtime.client().snapshot().admitted().isPresent(), "Intent survives unavailable data authorization");
            assertTrue(rig.runtime.assemblySnapshot().orElseThrow().context().isEmpty());
            assertEquals(1, rig.messages.stream().filter(message -> message.type() == MessageType.ACTIVATE).count());
        }
    }



    @Test
    void I08_maxSequenceTraversesTheCapturedContextWithoutWrap() throws Exception
    {
        try(var rig = new Rig(true))
        {
            rig.play();
            rig.sequence = Long.MAX_VALUE;
            rig.emit(jpeg(48));
            rig.until(() -> rig.runtime.client().snapshot().presented() == 1);
            assertEquals(Long.MAX_VALUE, rig.runtime.client().snapshot().lastPresented());
            var snapshot = rig.runtime.assemblySnapshot().orElseThrow();
            assertEquals(Long.MAX_VALUE, snapshot.high().orElseThrow());
            assertEquals(Long.MAX_VALUE - 511, snapshot.lower().orElseThrow());
            assertEquals(Long.MAX_VALUE, snapshot.lastOffered().orElseThrow());
            assertTrue(rig.runtime.deliver(rig.envelopes.getFirst()));
            rig.until(() -> rig.runtime.assemblySnapshot().orElseThrow().metrics().rejectedPackets() > 0);
            assertEquals(1, rig.runtime.client().snapshot().accepted());
            assertEquals(1, rig.runtime.client().snapshot().presented());
        }
    }



    @Test
    void I24_zeroBudgetWithPendingResourcesIsOnlyAQuery() throws Exception
    {
        try(var rig = new Rig(true))
        {
            rig.play();
            var release = rig.blockCoordinator();
            try
            {
                rig.runtime.requestShutdown();
                var joins = new AtomicLong();
                assertFalse(assertDoesNotThrow(() -> rig.runtime.awaitTermination(Duration.ZERO,
                        () -> 0L, (thread, nanos) -> joins.incrementAndGet())));
                assertEquals(0, joins.get());
                assertTrue(rig.runtime.client().snapshot().admitted().isPresent());
                assertFalse(rig.runtime.client().snapshot().shutdownComplete());
                assertTrue(rig.runtime.failure().isEmpty());
            }
            finally
            {
                release.countDown();
                rig.runtime.warmup(hosts -> { });
            }
        }
    }


    @Test
    void I24_zeroBudgetAfterPhysicalTerminationReturnsTrue()
    {
        try(var rig = new Rig(true))
        {
            rig.play();
            rig.runtime.requestShutdown();
            rig.until(() -> rig.runtime.client().snapshot().admitted().isEmpty());
            assertTrue(rig.runtime.awaitTermination(Duration.ofSeconds(2)));
            assertTrue(rig.runtime.client().snapshot().shutdownComplete());
            assertTrue(assertDoesNotThrow(() -> rig.runtime.awaitTermination(Duration.ZERO)));
            assertTrue(rig.runtime.failure().isEmpty());
        }
    }


    @Test
    void I24_positiveBudgetConsumedByCoordinatorDoesNotReachPresenterAsZero() throws Exception
    {
        try(var rig = new Rig(true))
        {
            rig.play();
            var release = rig.blockCoordinator();
            try
            {
                rig.runtime.requestShutdown();
                var waitClock = new AtomicLong();
                var joins = new AtomicLong();
                assertFalse(assertDoesNotThrow(() -> rig.runtime.awaitTermination(Duration.ofNanos(50),
                        waitClock::get, (thread, nanos) ->
                        {
                            assertTrue(thread.isAlive());
                            assertEquals(50, nanos);
                            joins.incrementAndGet();
                            waitClock.addAndGet(nanos);
                        })));
                assertEquals(1, joins.get());
                assertEquals(50, waitClock.get());
                assertTrue(rig.runtime.client().snapshot().admitted().isPresent());
                assertFalse(rig.runtime.client().snapshot().shutdownComplete());
                assertTrue(rig.runtime.failure().isEmpty());
            }
            finally
            {
                release.countDown();
                rig.runtime.warmup(hosts -> { });
            }
        }
    }


    @Test
    void I24_appTimeoutSignalsEveryOtherResourceWithRemainingZero()
    {
        var clock = new AtomicLong();
        var calls = new ArrayList<String>();
        var client = new OttApplication.ShutdownActions(left -> fail("Already requested"), left ->
        {
            assertEquals(50, left.toNanos());
            clock.set(50);
            return false;
        }, Optional::empty);
        var result = OttApplication.awaitClientShutdown(Duration.ofNanos(50), client,
                shutdownActions("overlay", calls, null), shutdownActions("video", calls, null), clock::get, null);
        assertFalse(result.complete());
        assertNull(result.failure());
        assertEquals(List.of("overlay.stop=0", "video.stop=0", "overlay.await=0", "video.await=0"), calls);
    }


    @Test
    void I24_appPreservesPriorFailureAndSignalsVideoWhenOverlayStopAlsoThrows()
    {
        var original = new IllegalStateException("original client failure");
        var waitFailure = new IllegalArgumentException("client await failed");
        var calls = new ArrayList<String>();
        var client = new OttApplication.ShutdownActions(left -> fail("Already requested"), left ->
        {
            throw waitFailure;
        }, () -> Optional.of(original));
        var result = assertDoesNotThrow(() -> OttApplication.awaitClientShutdown(Duration.ZERO, client,
                shutdownActions("overlay", calls, new AssertionError("overlay cleanup")),
                shutdownActions("video", calls, null), () -> 0L, null));
        assertFalse(result.complete());
        assertSame(original, result.failure());
        assertSame(waitFailure, result.secondary());
        assertEquals(List.of("overlay.stop=0", "video.stop=0", "overlay.await=0", "video.await=0"), calls);
        assertEquals(0, original.getSuppressed().length, "Do not mutate or self-suppress the original");
    }


    @Test
    void I24_appPreservesUnexpectedErrorAndStillSignalsEveryResource()
    {
        var original = new AssertionError("original client Error");
        var secondary = new IllegalStateException("overlay cleanup");
        var calls = new ArrayList<String>();
        var client = new OttApplication.ShutdownActions(left -> fail("Already requested"), left ->
        {
            throw original;
        }, Optional::empty);
        var result = assertDoesNotThrow(() -> OttApplication.awaitClientShutdown(Duration.ZERO, client,
                shutdownActions("overlay", calls, secondary), shutdownActions("video", calls, null), () -> 0L, null));
        assertFalse(result.complete());
        assertSame(original, result.failure());
        assertSame(secondary, result.secondary());
        assertEquals(List.of("overlay.stop=0", "video.stop=0", "overlay.await=0", "video.await=0"), calls);
    }


    @Test
    void I24_appReusesTheOriginalDeadlineAfterExhaustion()
    {
        var clock = new AtomicLong(5);
        var deadline = pt.uminho.esr.ott.server.StreamingServer.ShutdownBudget.start(0, Duration.ofNanos(50));
        var calls = new ArrayList<String>();
        var client = new OttApplication.ShutdownActions(left -> fail("Already requested"), left ->
        {
            calls.add("client.await=" + left.toNanos());
            clock.set(50);
            return false;
        }, Optional::empty);
        var overlay = shutdownActions("overlay", calls, null);
        var video = shutdownActions("video", calls, null);
        assertFalse(OttApplication.awaitClientShutdown(deadline, client, overlay, video, clock::get, null).complete());
        assertFalse(OttApplication.awaitClientShutdown(deadline, client, overlay, video, clock::get, null).complete());
        assertEquals(List.of("client.await=45", "overlay.stop=0", "video.stop=0", "overlay.await=0", "video.await=0",
                "client.await=0", "overlay.stop=0", "video.stop=0", "overlay.await=0", "video.await=0"), calls);
    }


    private static OttApplication.ShutdownActions shutdownActions(String name, List<String> calls, Throwable failure)
    {
        return new OttApplication.ShutdownActions(left ->
        {
            calls.add(name + ".stop=" + left.toNanos());
            if(failure instanceof RuntimeException runtime)
                throw runtime;
            if(failure instanceof Error error)
                throw error;
        }, left ->
        {
            calls.add(name + ".await=" + left.toNanos());
            return true;
        }, Optional::empty);
    }



    //* === Auxiliar === *

    private static RoutingService.ClientCommand command(RoutingService.ClientAction action, UUID stream,
            UUID token, long generation)
    {
        return new RoutingService.ClientCommand(UUID.randomUUID(), action, stream, token, generation);
    }


    private static byte[] jpeg(int width) throws Exception
    {
        var image = new BufferedImage(width, width, BufferedImage.TYPE_INT_RGB);
        for(int y = 0; y < width; y++)
        {
            for(int x = 0; x < width; x++)
            {
                image.setRGB(x, y, (x * 719 + y * 65537) & 0xffffff);
            }
        }
        var bytes = new ByteArrayOutputStream();
        assertTrue(ImageIO.write(image, "JPEG", bytes));
        image.flush();
        return bytes.toByteArray();
    }


    private static NodeConfiguration config(boolean source)
    {
        var streams = source ? List.of(
                new StreamConfiguration(Path.of("test"), STREAM, "S", "A", Path.of("unused-a"), 10, true),
                new StreamConfiguration(Path.of("test"), OTHER, "S", "B", Path.of("unused-b"), 10, true))
                : List.<StreamConfiguration>of();
        return new NodeConfiguration(Path.of("test"), source ? "S" : "C", source ? NodeRole.SERVER : NodeRole.CLIENT,
                "127.0.0.1", "127.0.0.1", 19001, 19101,
                Optional.of(new NodeConfiguration.BootstrapContact("127.0.0.1", 19000)),
                Optional.empty(), Optional.empty(), Optional.empty(), Optional.empty(), streams,
                RuntimeConfiguration.defaults());
    }


    private static final class Owner implements NeighborManager.SerialOwner
    {
        private final ConcurrentLinkedQueue<Runnable> tasks = new ConcurrentLinkedQueue<>();
        private final List<Runnable> hooks = new CopyOnWriteArrayList<>();
        private final ThreadLocal<Boolean> inside = ThreadLocal.withInitial(() -> false);
        private volatile boolean stopped;
        private volatile boolean reject;

        public int capacity()

        {

            return 4096;

        }
        public boolean isOwnerThread()
        {
            return inside.get();
        }
        public boolean offer(Runnable task)
        {
            return !reject && !stopped && tasks.offer(task);
        }
        public NeighborManager.Registration onStop(Runnable task)
        {
            hooks.add(task); return () -> hooks.remove(task);
        }
        public void fail(Throwable cause)
        {
            requestClose();
        }
        public void requestClose()
        {
            if(!stopped)
            {
                stopped = true;
                tasks.add(() -> hooks.forEach(Runnable::run));
            }
        }
        public boolean awaitTermination(Duration budget)
        {
            return stopped && tasks.isEmpty();
        }
        public void close()
        {
            requestClose();
        }
        void run(Runnable task)
        {
            inside.set(true);
            try
            {
                task.run();
            }
            finally
            {
                inside.set(false);
            }
        }
        void drain()
        {
            for(int i = 0; i < 10000; i++)
            {
                var task = tasks.poll();
                if(task == null)
                    return;
                run(task);
            }
            org.junit.jupiter.api.Assertions.fail("Owner busy loop");
        }
    }


    private static final class Timer implements RoutingService.Scheduler
    {
        private boolean closed;
        public RoutingService.Ticket schedule(Runnable action, long delay) { return () -> { }; }
        public void requestClose()
        {
            closed = true;
        }
        public boolean awaitTermination(Duration budget)
        {
            return closed;
        }
        public int physicalJobs()
        {
            return 0;
        }
    }


    private static final class Rig implements AutoCloseable
    {
        private final AtomicLong clock = new AtomicLong();
        private final Owner owner = new Owner();
        private final RoutingService router;
        private final ClientRuntime runtime;
        private RoutingService.LocalClientAccess access;
        private Neighbor.Session parent;
        private ControlMessage initialAck;
        private final List<RoutingService.ClientReceipt> receipts = new ArrayList<>();
        private final List<StreamForwarder.LocalDatagram> envelopes = new CopyOnWriteArrayList<>();
        private final StreamForwarder forwarder;
        private volatile boolean captureOnly;
        private volatile boolean holdProjection;
        private final List<ControlMessage> messages = new ArrayList<>();
        private boolean receiptWasCommitted = true;
        private long sequence;

        Rig(boolean runtime)
        {
            this(runtime, false, cause -> { });
        }

        Rig(boolean runtime, boolean remote, Consumer<Throwable> fatal)
        {
            router = new RoutingService(config(!remote), remote ? new UUID(3, 1) : EPOCH, owner,
                    (session, message) ->
                    {
                        messages.add(message);
                        return CompletableFuture.completedFuture(Connection.SendResult.ACCEPTED);
                    },
                    event -> assertFalse(event.fatal(), event.toString()), clock::get, new Timer(),
                    new RoutingTable.Limits(64, 256, 63, 8));
            owner.run(router::start);
            owner.drain();
            this.runtime = runtime ? new ClientRuntime(config(false), clock::get, fatal, false) : null;
            if(runtime)
            {
                this.runtime.authorization(router::snapshot);
                owner.run(() ->
                {
                    var target = this.runtime.listener();
                    var binding = router.bindLocalClientOnOwner(new RoutingService.LocalClientListener()
                    {
                        public void onProjectionOnOwner(RoutingService.ClientProjection value)
                        {
                            if(!holdProjection)
                                target.onProjectionOnOwner(value);
                        }
                        public void onReceiptOnOwner(RoutingService.ClientReceipt value)
                        {
                            receipts.add(value);
                            target.onReceiptOnOwner(value);
                        }
                        public void onStoppedOnOwner()
                        {
                            target.onStoppedOnOwner();
                        }
                    });
                    this.runtime.bindOnOwner(binding, new OverlayNode.OwnerAccess()
                    {
                        public boolean isOwnerThread()
                        {
                            return owner.isOwnerThread();
                        }
                        public boolean offer(Runnable task)
                        {
                            return owner.offer(task);
                        }
                        public void fail(Throwable cause)
                        {
                            owner.fail(cause);
                        }
                    });
                });
            }
            forwarder = StreamForwarder.withTrustedLocalDelivery(router::snapshot, (peer, bytes) -> true,
                    envelope ->
                    {
                        envelopes.add(envelope);
                        return captureOnly || this.runtime != null && this.runtime.deliver(envelope);
                    }, 256, clock::get, host -> remote
                            ? Optional.of(List.of(java.net.InetAddress.getLoopbackAddress())) : Optional.empty());
        }

        CountDownLatch blockCoordinator() throws Exception
        {
            var entered = new CountDownLatch(1);
            var release = new CountDownLatch(1);
            runtime.warmup(hosts ->
            {
                entered.countDown();
                try
                {
                    release.await();
                }
                catch(InterruptedException problem)
                {
                    Thread.currentThread().interrupt();
                    throw new IllegalStateException(problem);
                }
            });
            assertTrue(entered.await(2, TimeUnit.SECONDS));
            return release;
        }

        void confirmRemote()
        {
            announceParent();
            until(() -> runtime.client().snapshot().catalog().containsKey(STREAM));
            assertTrue(runtime.client().play(STREAM));
            until(() -> runtime.client().snapshot().admitted().isPresent());
            var request = messages.stream().filter(message -> message.type() == MessageType.ACTIVATE).toList().getLast();
            var activation = (ControlMessage.Activation)request.payload();
            initialAck = new ControlMessage(MessageType.ACTIVATE_ACK, request.requestId(), "S", EPOCH,
                    new ControlMessage.ActivationAck(STREAM, EPOCH, activation.subscriptionId(), activation.revision(), 6000));
            owner.run(() -> router.onNeighborEvent(new NeighborManager.Received(parent, initialAck)));
            until(() -> runtime.assemblySnapshot().map(state -> state.context().isPresent()).orElse(false));
        }

        void withdrawParent(long generation)
        {
            owner.run(() -> router.onNeighborEvent(new NeighborManager.Received(parent,
                    new ControlMessage(MessageType.STREAM_WITHDRAW, UUID.randomUUID(), "S", EPOCH,
                            new ControlMessage.Withdrawal(STREAM, EPOCH, generation)))));
        }

        void announceNextParent(long generation)
        {
            owner.run(() -> router.onNeighborEvent(new NeighborManager.Received(parent,
                    new ControlMessage(MessageType.STREAM_ANNOUNCE, UUID.randomUUID(), "S", EPOCH,
                            new ControlMessage.Announcement(new ControlMessage.StreamInfo(STREAM, "S", "A", 1, 10, EPOCH),
                                    generation, 0, List.of("S"))))));
        }

        void announceParent()
        {
            var session = new Neighbor.Session("S", EPOCH, UUID.randomUUID(),
                    new ControlMessage.Endpoint("S", EPOCH, "127.0.0.1", 19002, 19102, NodeRole.SERVER));
            parent = session;
            owner.run(() -> router.onNeighborEvent(new NeighborManager.NeighborUp(session)));
            owner.run(() -> router.onMetrics(new NetworkMonitor.Updated(new LinkMetrics(session,
                    LinkMetrics.State.MEASURED, java.util.OptionalDouble.of(10), java.util.OptionalLong.of(10),
                    1, false, java.util.OptionalLong.of(clock.get()), 0))));
            owner.run(() -> router.onNeighborEvent(new NeighborManager.Received(session,
                    new ControlMessage(MessageType.STREAM_ANNOUNCE, UUID.randomUUID(), "S", EPOCH,
                            new ControlMessage.Announcement(new ControlMessage.StreamInfo(STREAM, "S", "A", 1, 10, EPOCH),
                                    1, 0, List.of("S"))))));
            owner.drain();
        }

        void bind()
        {
            owner.run(() -> access = router.bindLocalClientOnOwner(new RoutingService.LocalClientListener()
            {
                public void onProjectionOnOwner(RoutingService.ClientProjection value)
                {
                    assertTrue(owner.isOwnerThread());
                }
                public void onReceiptOnOwner(RoutingService.ClientReceipt receipt)
                {
                    assertTrue(owner.isOwnerThread());
                    receipts.add(receipt);
                    if(receipt.kind() == RoutingService.ClientReplyKind.RELEASED)
                        receiptWasCommitted &= router.snapshot().clientGrants().isEmpty();
                }
                public void onStoppedOnOwner()
                {
                    assertTrue(owner.isOwnerThread());
                }
            }));
        }

        void play()
        {
            until(() -> runtime.client().snapshot().catalog().containsKey(STREAM));
            assertTrue(runtime.client().play(STREAM));
            until(() -> runtime.client().snapshot().admitted().isPresent()
                    && router.snapshot().clientGrants().containsKey(STREAM));
        }

        void emit(byte[] jpeg)
        {
            var confirmation = router.snapshot().forwarding().get(STREAM);
            if(confirmation.localSource())
            {
                assertTrue(forwarder.injectLocalFrame(new StreamingServer.FrameEmission(STREAM, EPOCH,
                        sequence++, clock.get(), jpeg.length, jpeg, confirmation)));
            }else{
                try
                {
                    for(var packet : StreamPacket.fragment(STREAM, EPOCH, sequence++, clock.get(), jpeg))
                    {
                        assertTrue(forwarder.acceptDatagram(StreamPacket.encode(packet),
                                new java.net.InetSocketAddress("127.0.0.1", parent.endpoint().dataPort())));
                    }
                }
                catch(pt.uminho.esr.ott.protocol.ProtocolException problem)
                {
                    throw new AssertionError(problem);
                }
            }
        }

        void until(BooleanSupplier condition)
        {
            long began = System.nanoTime();
            while(!condition.getAsBoolean())
            {
                owner.drain();
                if(System.nanoTime() - began > Duration.ofSeconds(3).toNanos())
                    fail("Condition timeout: " + (runtime == null ? router.snapshot() : runtime.status())
                            + " failure=" + (runtime == null ? "NONE" : runtime.failure()));
                Thread.yield();
            }
            owner.drain();
        }

        public void close()
        {
            if(runtime != null)
            {
                runtime.requestShutdown();
                until(() -> runtime.client().snapshot().admitted().isEmpty());
                assertTrue(runtime.awaitTermination(Duration.ofSeconds(2)));
            }
            forwarder.requestShutdown();
            assertTrue(forwarder.awaitTermination(Duration.ofSeconds(2)));
            router.requestClose();
            owner.drain();
            assertTrue(router.awaitTermination(Duration.ofSeconds(1)));
        }
    }
}
