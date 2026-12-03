package pt.uminho.esr.ott.client;

import pt.uminho.esr.ott.streaming.StreamPacket;

import java.time.Duration;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Optional;
import java.util.OptionalLong;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;
import java.util.function.LongSupplier;
import java.util.function.Supplier;

/** Bounded, caller-driven reassembly of one explicitly admitted stream. */
public final class FrameAssembler implements AutoCloseable
{
    //* === Atributos e Variáveis === *
    public static final int TERMINAL_WINDOW = 512;
    private static final int BITMAP_WORDS = (StreamPacket.MAX_FRAGMENTS + 63) / 64;
    private static final Reason[] REASONS = Reason.values();
    private final UUID streamId;
    private final Limits limits;
    private final long durationNanos;
    private final LongSupplier clock;
    private final FrameSink sink;
    private final Object issuer = new Object();
    private final AtomicReference<Thread> operationOwner = new AtomicReference<>();
    private final Assembly[] slots;
    private final byte[] terminal = new byte[TERMINAL_WINDOW];
    private final long[] reasons = new long[REASONS.length];

    private Phase phase = Phase.NEW;
    private ContextHandle context;
    private UUID epoch;
    private boolean revisionKnown;
    private long revision;
    private boolean highKnown;
    private long high;
    private boolean offeredKnown;
    private long lastOffered;
    private boolean observed;
    private long now;
    private int size;
    private long reservedBytes;
    private long acceptedPackets;
    private long duplicatePackets;
    private long rejectedPackets;
    private long attempts;
    private long admitted;
    private long refused;
    private long outputFailures;
    private long discardedFrames;
    private boolean saturated;
    private boolean dirty;
    private Throwable primary;
    private Throwable secondary;
    private Throwable poison;
    private Step step;
    private volatile View view;



    //* === Construtores === *

    public FrameAssembler(UUID streamId, Limits limits, LongSupplier clock, FrameSink sink)
    {
        this.streamId = Objects.requireNonNull(streamId, "streamId");
        this.limits = Objects.requireNonNull(limits, "limits");
        this.clock = Objects.requireNonNull(clock, "clock");
        this.sink = Objects.requireNonNull(sink, "sink");
        durationNanos = limits.deadline().toNanos();
        slots = new Assembly[limits.maxFrames()];
        publish();
    }



    //* === Métodos Públicos === *

    public ContextChange installContext(long controlRevision, UUID serverEpoch)
    {
        return mutate(() -> validateInstall(controlRevision, serverEpoch), () ->
        {
            if(phase == Phase.CLOSED || phase == Phase.FAILED)
                return change(phase == Phase.CLOSED ? ContextStatus.CLOSED : ContextStatus.FAILED);
            if(revisionKnown && controlRevision < revision)
                return change(ContextStatus.STALE);
            if(revisionKnown && controlRevision == revision)
                return change(phase == Phase.ACTIVE ? ContextStatus.UNCHANGED : ContextStatus.STALE);

            context = null;
            clearAssemblies(Reason.CONTEXT_REPLACED);
            if(!serverEpoch.equals(epoch))
            {
                Arrays.fill(terminal, (byte) 0);
                highKnown = false;
                offeredKnown = false;
            }

            epoch = serverEpoch;
            revision = controlRevision;
            revisionKnown = true;
            context = new ContextHandle(issuer, streamId, epoch, revision);
            phase = Phase.ACTIVE;
            dirty = true;
            return change(ContextStatus.INSTALLED);
        });
    }


    public ContextChange revoke(ContextHandle expected)
    {
        return mutate(() -> { }, () ->
        {
            if(phase == Phase.CLOSED || phase == Phase.FAILED)
                return change(phase == Phase.CLOSED ? ContextStatus.CLOSED : ContextStatus.FAILED);
            if(!current(expected))
                return change(ContextStatus.STALE);

            context = null;
            phase = Phase.INACTIVE;
            clearAssemblies(Reason.REVOKED);
            dirty = true;
            return change(ContextStatus.REVOKED);
        });
    }


    public StepResult accept(ContextHandle expected, StreamPacket fragment)
    {
        return mutate(() ->
        {
            if(current(expected))
                Objects.requireNonNull(fragment, "fragment");
        }, () -> receive(expected, fragment));
    }


    public StepResult advanceTime(ContextHandle expected)
    {
        return mutate(() -> { }, () ->
        {
            Reason gate = gate(expected);
            if(gate != Reason.NONE)
                return result(Disposition.REJECTED, gate);

            maintainAndDrain();
            return result(Disposition.TICK, Reason.NONE);
        });
    }


    @Override
    public void close()
    {
        mutate(() -> { }, () ->
        {
            if(phase == Phase.CLOSED)
                return null;

            context = null;
            clearAssemblies(Reason.CLOSED);
            Arrays.fill(terminal, (byte) 0);
            if(phase != Phase.FAILED)
                phase = Phase.CLOSED;
            dirty = true;
            return null;
        });
    }



    //* === Getters === *

    public Snapshot snapshot()
    {
        return view.snapshot();
    }


    public Optional<Deadline> nextDeadline()
    {
        return view.deadline();
    }


    public Optional<Throwable> failure()
    {
        return view.primary();
    }


    public Optional<Throwable> secondaryFailure()
    {
        return view.secondary();
    }



    //* === Lógica === *

    private StepResult receive(ContextHandle expected, StreamPacket packet)
    {
        Reason gate = gate(expected);
        if(gate != Reason.NONE)
            return result(Disposition.REJECTED, gate);

        maintainAndDrain();
        Reason invalid = validateScalars(packet);
        if(invalid != Reason.NONE)
            return rejectAndFinish(invalid);
        invalid = sequenceRejection(packet.frameSeq());
        if(invalid != Reason.NONE)
            return rejectAndFinish(invalid);

        byte[] payload = packet.payload();
        long offset = Math.multiplyExact((long) packet.fragmentIndex(), StreamPacket.MAX_PAYLOAD_BYTES);
        long end = Math.addExact(offset, payload.length);
        long expectedLength = Math.min(StreamPacket.MAX_PAYLOAD_BYTES, packet.frameLength() - offset);
        if(payload.length != expectedLength || end > packet.frameLength())
            return rejectAndFinish(Reason.INVALID_FRAGMENT);

        maintainAndDrain();
        invalid = sequenceRejection(packet.frameSeq());
        if(invalid != Reason.NONE)
            return rejectAndFinish(invalid);

        advanceHorizon(packet.frameSeq());
        Assembly assembly = find(packet.frameSeq());
        if(assembly == null)
        {
            if(size == slots.length)
                discard(oldest(), Reason.REASSEMBLY_OVERFLOW);

            assembly = new Assembly(packet.frameSeq(), packet.mediaTimeUs(),
                    Math.toIntExact(packet.frameLength()), packet.fragmentCount(), now);
            slots[size++] = assembly;
            reservedBytes = Math.addExact(reservedBytes, assembly.bytes.length);
            dirty = true;
        }

        if(assembly.mediaTimeUs != packet.mediaTimeUs() || assembly.bytes.length != packet.frameLength()
                || assembly.fragmentCount != packet.fragmentCount())
        {
            discard(assembly, Reason.METADATA_CONFLICT);
            return rejectAndFinish(Reason.METADATA_CONFLICT, true);
        }

        int index = packet.fragmentIndex();
        int start = Math.toIntExact(offset);
        if(assembly.contains(index))
        {
            if(Arrays.equals(assembly.bytes, start, Math.toIntExact(end), payload, 0, payload.length))
            {
                duplicatePackets = increment(duplicatePackets);
                count(Reason.DUPLICATE);
                maintainAndDrain();
                return result(Disposition.DUPLICATE, Reason.DUPLICATE);
            }

            discard(assembly, Reason.PAYLOAD_CONFLICT);
            return rejectAndFinish(Reason.PAYLOAD_CONFLICT, true);
        }

        int nextBytes = Math.addExact(assembly.receivedBytes, payload.length);
        if(nextBytes > assembly.bytes.length)
            throw new IllegalStateException("Fragment coverage exceeds frame length");
        System.arraycopy(payload, 0, assembly.bytes, start, payload.length);
        assembly.mark(index);
        assembly.receivedBytes = nextBytes;
        assembly.receivedCount++;
        if(assembly.receivedCount == assembly.fragmentCount && nextBytes != assembly.bytes.length)
            throw new IllegalStateException("Complete coverage has inconsistent length");
        acceptedPackets = increment(acceptedPackets);
        maintainAndDrain();
        return result(Disposition.ACCEPTED, Reason.NONE);
    }


    private void maintainAndDrain()
    {
        observeAndExpire();
        while(size > 0)
        {
            Assembly head = head();
            if(!head.ready())
                return;

            observeAndExpire();
            if(size == 0)
                return;
            head = head();
            if(!head.ready())
                return;

            remove(head);
            finalizeSequence(head.sequence, Reason.OFFERED);
            lastOffered = head.sequence;
            offeredKnown = true;
            attempts = increment(attempts);
            step.attempts++;
            publish();
            OfferResult offered;
            try
            {
                offered = Objects.requireNonNull(sink.tryOffer(new Frame(streamId, epoch,
                        head.sequence, head.mediaTimeUs, head.bytes)), "sink result");

            }catch(RuntimeException | Error failure){
                outputFailures = increment(outputFailures);
                count(Reason.OUTPUT_FAILURE);
                throw failure;
            }

            if(offered == OfferResult.ADMITTED)
            {
                admitted = increment(admitted);
                step.admitted++;

            }else{
                refused = increment(refused);
                step.refused++;
                count(Reason.OUTPUT_REFUSED);
                finalizeSequence(head.sequence, Reason.OUTPUT_REFUSED);
            }

            throwIfPoisoned();
            observeAndExpire();
        }
    }


    private void observeAndExpire()
    {
        long sampled = clock.getAsLong();
        throwIfPoisoned();
        if(observed && sampled - now < 0)
            throw new IllegalStateException("Monotonic clock regressed or exceeded horizon");
        now = sampled;
        observed = true;
        dirty = true;
        int index = 0;
        while(index < size)
        {
            Assembly assembly = slots[index];
            if(age(assembly) >= durationNanos)
                discard(assembly, assembly.ready() ? Reason.ORDER_WAIT_EXPIRED : Reason.FRAME_TIMEOUT);
            else
                index++;
        }
    }


    private void advanceHorizon(long sequence)
    {
        if(!highKnown)
        {
            high = sequence;
            highKnown = true;
            dirty = true;
            return;
        }
        if(sequence <= high)
            return;

        long delta = sequence - high;
        if(delta >= TERMINAL_WINDOW)
            Arrays.fill(terminal, (byte) 0);
        else
        {
            int oldSlot = slot(high);
            for(int offset = 1; offset <= (int) delta; offset++)
            {
                terminal[(oldSlot + offset) & (TERMINAL_WINDOW - 1)] = 0;
            }
        }

        high = sequence;
        dirty = true;
        int index = 0;
        while(index < size)
        {
            if(slots[index].sequence < lower())
                discard(slots[index], Reason.WINDOW_ADVANCED);
            else
                index++;
        }
    }



    //* === Auxiliar === *

    private <T> T mutate(Runnable validation, Supplier<T> action)
    {
        enter();
        dirty = false;
        poison = null;
        try
        {
            step = new Step();
            validation.run();
            try
            {
                T result = action.get();
                throwIfPoisoned();
                if(dirty)
                    publish();
                return result;

            }catch(RuntimeException | Error failure){
                remember(failure);
                phase = Phase.FAILED;
                context = null;
                clearAssemblies(Reason.FAILED);
                Arrays.fill(terminal, (byte) 0);
                try
                {
                    publish();

                }catch(RuntimeException | Error publicationFailure){
                    remember(publicationFailure);
                }
                throw propagate(primary);
            }

        }finally{
            step = null;
            operationOwner.set(null);
        }
    }


    private void enter()
    {
        Thread caller = Thread.currentThread();
        if(operationOwner.compareAndSet(null, caller))
            return;

        IllegalStateException failure = new IllegalStateException("Overlapping or reentrant assembler mutation");
        if(operationOwner.get() == caller)
        {
            remember(failure);
            poison = primary;
        }
        throw failure;
    }


    private void validateInstall(long controlRevision, UUID serverEpoch)
    {
        Objects.requireNonNull(serverEpoch, "serverEpoch");
        if(controlRevision < 0)
            throw new IllegalArgumentException("Nonnegative control revision required");
        if(phase != Phase.CLOSED && phase != Phase.FAILED && revisionKnown
                && controlRevision == revision && !serverEpoch.equals(epoch))
            throw new IllegalArgumentException("Same revision has contradictory epoch");
    }


    private Reason validateScalars(StreamPacket packet)
    {
        if(!streamId.equals(packet.streamId()))
            return Reason.WRONG_STREAM;
        if(!epoch.equals(packet.sessionId()))
            return Reason.WRONG_EPOCH;
        long length = packet.frameLength();
        if(packet.frameSeq() < 0 || packet.mediaTimeUs() < 0 || length < 1
                || length > StreamPacket.MAX_FRAME_BYTES)
            return Reason.INVALID_FRAGMENT;
        int count = 1 + (int) ((length - 1) / StreamPacket.MAX_PAYLOAD_BYTES);
        if(packet.fragmentCount() != count || count > StreamPacket.MAX_FRAGMENTS
                || packet.fragmentIndex() < 0 || packet.fragmentIndex() >= count)
            return Reason.INVALID_FRAGMENT;
        return Reason.NONE;
    }


    private Reason sequenceRejection(long sequence)
    {
        if(highKnown && sequence < lower())
            return Reason.STALE_SEQUENCE;
        if(offeredKnown && sequence <= lastOffered)
            return Reason.ALREADY_OFFERED;
        if(highKnown && sequence <= high && terminal[slot(sequence)] != 0)
            return Reason.FINALIZED;
        return Reason.NONE;
    }


    private Reason gate(ContextHandle expected)
    {
        switch(phase)
        {
            case CLOSED:
                return Reason.CLOSED;

            case FAILED:
                return Reason.FAILED;

            case NEW:
            case INACTIVE:
                return Reason.INACTIVE;

            case ACTIVE:
                return current(expected) ? Reason.NONE : Reason.STALE_CONTEXT;

            default:
                throw new IllegalStateException("Unknown phase");
        }
    }


    private boolean current(ContextHandle expected)
    {
        return phase == Phase.ACTIVE && expected != null && expected == context && expected.issuer == issuer;
    }


    private ContextChange change(ContextStatus status)
    {
        return new ContextChange(status, Optional.ofNullable(context));
    }


    private StepResult rejectAndFinish(Reason reason)
    {
        return rejectAndFinish(reason, false);
    }


    private StepResult rejectAndFinish(Reason reason, boolean counted)
    {
        rejectedPackets = increment(rejectedPackets);
        if(!counted)
            count(reason);
        maintainAndDrain();
        return result(Disposition.REJECTED, reason);
    }


    private StepResult result(Disposition disposition, Reason reason)
    {
        if(dirty)
            publish();
        return new StepResult(disposition, reason, step.attempts, step.admitted,
                step.refused, step.discarded, view.deadline());
    }


    private Assembly find(long sequence)
    {
        for(int index = 0; index < size; index++)
        {
            if(slots[index].sequence == sequence)
                return slots[index];
        }
        return null;
    }


    private Assembly head()
    {
        Assembly selected = slots[0];
        for(int index = 1; index < size; index++)
        {
            if(slots[index].sequence < selected.sequence)
                selected = slots[index];
        }
        return selected;
    }


    private Assembly oldest()
    {
        Assembly selected = slots[0];
        long greatestAge = age(selected);
        for(int index = 1; index < size; index++)
        {
            long candidateAge = age(slots[index]);
            if(candidateAge > greatestAge)
            {
                selected = slots[index];
                greatestAge = candidateAge;
            }
        }
        return selected;
    }


    private long age(Assembly assembly)
    {
        long elapsed = now - assembly.firstSeen;
        if(elapsed < 0)
            throw new IllegalStateException("Assembly exceeded monotonic horizon");
        return elapsed;
    }


    private long lower()
    {
        return high >= TERMINAL_WINDOW - 1 ? high - (TERMINAL_WINDOW - 1) : 0;
    }


    private static int slot(long sequence)
    {
        return (int) (sequence & (TERMINAL_WINDOW - 1));
    }


    private void remove(Assembly assembly)
    {
        for(int index = 0; index < size; index++)
        {
            if(slots[index] == assembly)
            {
                reservedBytes -= assembly.bytes.length;
                System.arraycopy(slots, index + 1, slots, index, size - index - 1);
                slots[--size] = null;
                dirty = true;
                return;
            }
        }
        throw new IllegalStateException("Assembly is not resident");
    }


    private void discard(Assembly assembly, Reason reason)
    {
        finalizeSequence(assembly.sequence, reason);
        remove(assembly);
        discardedFrames = increment(discardedFrames);
        count(reason);
        if(step != null)
            step.discarded++;
    }


    private void clearAssemblies(Reason reason)
    {
        while(size > 0)
        {
            discard(slots[0], reason);
        }
    }


    private void finalizeSequence(long sequence, Reason reason)
    {
        if(highKnown && sequence >= lower() && sequence <= high)
            terminal[slot(sequence)] = (byte) (reason.ordinal() + 1);
        dirty = true;
    }


    private long increment(long value)
    {
        dirty = true;
        if(value == Long.MAX_VALUE)
        {
            saturated = true;
            return value;
        }
        return value + 1;
    }


    private void count(Reason reason)
    {
        reasons[reason.ordinal()] = increment(reasons[reason.ordinal()]);
    }


    private void remember(Throwable failure)
    {
        if(primary == null)
            primary = failure;
        else if(primary != failure && secondary == null)
            secondary = failure;
        dirty = true;
    }


    private void throwIfPoisoned()
    {
        if(poison != null)
            throw propagate(poison);
    }


    private static RuntimeException propagate(Throwable failure)
    {
        if(failure instanceof Error error)
            throw error;
        return (RuntimeException) failure;
    }


    private void publish()
    {
        List<AssemblyView> assemblies = new ArrayList<>(size);
        int ready = 0;
        Assembly earliest = null;
        for(int index = 0; index < size; index++)
        {
            Assembly assembly = slots[index];
            assemblies.add(new AssemblyView(assembly.sequence, assembly.firstSeen, assembly.bytes.length,
                    assembly.fragmentCount, assembly.receivedCount, assembly.receivedBytes, assembly.ready()));
            if(assembly.ready())
                ready++;
            if(earliest == null || age(assembly) > age(earliest))
                earliest = assembly;
        }
        assemblies.sort(Comparator.comparingLong(AssemblyView::sequence));
        EnumMap<Reason, Long> counts = new EnumMap<>(Reason.class);
        for(Reason reason : REASONS)
        {
            counts.put(reason, reasons[reason.ordinal()]);
        }
        int finalized = 0;
        for(byte decision : terminal)
        {
            if(decision != 0)
                finalized++;
        }

        Metrics metrics = new Metrics(acceptedPackets, duplicatePackets, rejectedPackets, attempts,
                admitted, refused, outputFailures, discardedFrames, saturated, counts);
        Snapshot snapshot = new Snapshot(phase, Optional.ofNullable(context), Optional.ofNullable(epoch),
                revisionKnown ? OptionalLong.of(revision) : OptionalLong.empty(),
                observed ? OptionalLong.of(now) : OptionalLong.empty(),
                highKnown ? OptionalLong.of(high) : OptionalLong.empty(),
                highKnown ? OptionalLong.of(lower()) : OptionalLong.empty(),
                offeredKnown ? OptionalLong.of(lastOffered) : OptionalLong.empty(),
                size, ready, reservedBytes, finalized, assemblies, metrics);
        Optional<Deadline> deadline = phase == Phase.ACTIVE && earliest != null
                ? Optional.of(new Deadline(context, earliest.firstSeen, durationNanos)) : Optional.empty();
        view = new View(snapshot, deadline, Optional.ofNullable(primary), Optional.ofNullable(secondary));
        dirty = false;
    }



    //* === Tipos Públicos === *

    public enum Phase
    {
        NEW, ACTIVE, INACTIVE, CLOSED, FAILED
    }


    public enum ContextStatus
    {
        INSTALLED, UNCHANGED, REVOKED, STALE, CLOSED, FAILED
    }


    public enum Disposition
    {
        ACCEPTED, DUPLICATE, REJECTED, TICK
    }


    public enum OfferResult
    {
        ADMITTED, REFUSED
    }


    public enum Reason
    {
        NONE, INACTIVE, STALE_CONTEXT, WRONG_STREAM, WRONG_EPOCH, INVALID_FRAGMENT,
        STALE_SEQUENCE, ALREADY_OFFERED, FINALIZED, DUPLICATE, METADATA_CONFLICT,
        PAYLOAD_CONFLICT, FRAME_TIMEOUT, ORDER_WAIT_EXPIRED, REASSEMBLY_OVERFLOW,
        WINDOW_ADVANCED, CONTEXT_REPLACED, REVOKED, OFFERED, OUTPUT_REFUSED,
        OUTPUT_FAILURE, CLOSED, FAILED
    }


    @FunctionalInterface
    public interface FrameSink
    {
        OfferResult tryOffer(Frame frame);
    }


    public record Limits(int maxFrames, Duration deadline)
    {
        public Limits
        {
            Objects.requireNonNull(deadline, "deadline");
            if(maxFrames < 1 || maxFrames > 8 || deadline.compareTo(Duration.ofMillis(1)) < 0
                    || deadline.compareTo(Duration.ofMillis(Integer.MAX_VALUE)) > 0
                    || deadline.getNano() % 1_000_000 != 0)
                throw new IllegalArgumentException("Invalid reassembly limits");
        }


        public static Limits defaults()
        {
            return new Limits(8, Duration.ofMillis(250));
        }
    }


    public static final class ContextHandle
    {
        //* === Atributos e Variáveis === *
        private final Object issuer;
        private final UUID streamId;
        private final UUID serverEpoch;
        private final long revision;



        //* === Construtores === *

        private ContextHandle(Object issuer, UUID streamId, UUID serverEpoch, long revision)
        {
            this.issuer = issuer;
            this.streamId = streamId;
            this.serverEpoch = serverEpoch;
            this.revision = revision;
        }



        //* === Getters === *

        public UUID streamId()
        {
            return streamId;
        }


        public UUID serverEpoch()
        {
            return serverEpoch;
        }


        public long revision()
        {
            return revision;
        }
    }


    public static final class Frame
    {
        //* === Atributos e Variáveis === *
        private final UUID streamId;
        private final UUID serverEpoch;
        private final long frameSeq;
        private final long mediaTimeUs;
        private final byte[] bytes;



        //* === Construtores === *

        private Frame(UUID streamId, UUID serverEpoch, long frameSeq, long mediaTimeUs, byte[] bytes)
        {
            this.streamId = streamId;
            this.serverEpoch = serverEpoch;
            this.frameSeq = frameSeq;
            this.mediaTimeUs = mediaTimeUs;
            this.bytes = bytes;
        }



        //* === Getters === *

        public UUID streamId()
        {
            return streamId;
        }


        public UUID serverEpoch()
        {
            return serverEpoch;
        }


        public long frameSeq()
        {
            return frameSeq;
        }


        public long mediaTimeUs()
        {
            return mediaTimeUs;
        }


        public byte[] bytes()
        {
            return bytes.clone();
        }
    }


    public record ContextChange(ContextStatus status, Optional<ContextHandle> handle)
    {
    }


    public record StepResult(Disposition disposition, Reason reason, int attempts,
            int admitted, int refused, int discarded, Optional<Deadline> nextDeadline)
    {
    }


    public record Deadline(ContextHandle context, long beganNanos, long durationNanos)
    {
        public Deadline
        {
            Objects.requireNonNull(context, "context");
            if(durationNanos < 1 || durationNanos > 2_147_483_647_000_000L)
                throw new IllegalArgumentException("Invalid deadline duration");
        }


        public long remainingNanos(long now)
        {
            long elapsed = now - beganNanos;
            if(elapsed < 0)
                throw new IllegalArgumentException("Monotonic deadline horizon");
            return elapsed >= durationNanos ? 0 : durationNanos - elapsed;
        }
    }


    public record AssemblyView(long sequence, long firstSeenNanos, int length,
            int fragmentCount, int receivedCount, int receivedBytes, boolean ready)
    {
    }


    public record Metrics(long acceptedPackets, long duplicatePackets, long rejectedPackets,
            long attempts, long admitted, long refused, long outputFailures, long discardedFrames,
            boolean saturated, Map<Reason, Long> reasons)
    {
        public Metrics
        {
            reasons = Map.copyOf(reasons);
        }
    }


    public record Snapshot(Phase phase, Optional<ContextHandle> context, Optional<UUID> serverEpoch,
            OptionalLong controlRevision, OptionalLong observedAtNanos, OptionalLong high,
            OptionalLong lower, OptionalLong lastOffered, int assemblies, int ready,
            long reservedBytes, int terminalEntries, List<AssemblyView> frames, Metrics metrics)
    {
        public Snapshot
        {
            frames = List.copyOf(frames);
        }
    }



    //* === Tipos Auxiliares === *

    private record View(Snapshot snapshot, Optional<Deadline> deadline,
            Optional<Throwable> primary, Optional<Throwable> secondary)
    {
    }


    private static final class Step
    {
        //* === Atributos e Variáveis === *
        private int attempts;
        private int admitted;
        private int refused;
        private int discarded;
    }


    private static final class Assembly
    {
        //* === Atributos e Variáveis === *
        private final long sequence;
        private final long mediaTimeUs;
        private final long firstSeen;
        private final int fragmentCount;
        private final byte[] bytes;
        private final long[] bitmap = new long[BITMAP_WORDS];
        private int receivedCount;
        private int receivedBytes;



        //* === Construtores === *

        private Assembly(long sequence, long mediaTimeUs, int length, int fragmentCount, long firstSeen)
        {
            this.sequence = sequence;
            this.mediaTimeUs = mediaTimeUs;
            this.fragmentCount = fragmentCount;
            this.firstSeen = firstSeen;
            bytes = new byte[length];
        }



        //* === Lógica === *

        private boolean contains(int index)
        {
            return (bitmap[index >>> 6] & (1L << (index & 63))) != 0;
        }


        private void mark(int index)
        {
            bitmap[index >>> 6] |= 1L << (index & 63);
        }


        private boolean ready()
        {
            return receivedCount == fragmentCount && receivedBytes == bytes.length;
        }
    }
}
