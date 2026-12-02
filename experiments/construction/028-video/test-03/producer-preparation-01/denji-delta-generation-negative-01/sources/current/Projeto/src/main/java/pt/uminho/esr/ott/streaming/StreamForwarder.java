package pt.uminho.esr.ott.streaming;

import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.SocketAddress;
import java.time.Duration;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.BitSet;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.atomic.AtomicLong;
import java.util.concurrent.atomic.AtomicReference;
import java.util.function.LongSupplier;
import java.util.function.Supplier;
import pt.uminho.esr.ott.overlay.Neighbor;
import pt.uminho.esr.ott.protocol.ControlMessage;
import pt.uminho.esr.ott.protocol.ProtocolException;
import pt.uminho.esr.ott.routing.Route;
import pt.uminho.esr.ott.routing.RoutingService;
import pt.uminho.esr.ott.routing.Subscription;

/** Validates OTT1 ingress against the published forwarding view and fans out opaque bytes. */
public final class StreamForwarder implements AutoCloseable {
    public static final int DEDUP_WINDOW_FRAMES = 512;

    public enum DiscardReason {
        MALFORMED, NO_ROUTE, UNAUTHORIZED_UPSTREAM, LOCAL_SOURCE_UNAUTHORIZED,
        STALE_EPOCH, DUPLICATE, TOO_OLD, INCONSISTENT_FRAME, QUEUE_FULL,
        LOCAL_SOURCE_QUEUE_FULL, STALE_DOWNSTREAM, SEND_FAILED, LOCAL_DELIVERY_FAILED,
        INTERNAL_FAILURE, CLOSED
    }

    public record ForwardingMetrics(long accepted, long sent, long localDelivered,
            Map<DiscardReason, Long> discarded) {
        public ForwardingMetrics {
            discarded = Map.copyOf(discarded);
        }
    }

    @FunctionalInterface
    public interface DatagramSender {
        boolean send(Neighbor.Session session, byte[] datagram);
    }

    @FunctionalInterface
    public interface LocalDeliveryPort {
        boolean deliver(UUID streamId, byte[] datagram);
    }

    @FunctionalInterface
    public interface TrustedLocalDeliveryPort
    {
        boolean deliver(LocalDatagram datagram);
    }

    public static final class LocalDatagram
    {
        private final RoutingService.ClientGrant grant;
        private final Route.Confirmation confirmation;
        private final byte[] bytes;

        private LocalDatagram(RoutingService.ClientGrant grant, Route.Confirmation confirmation, byte[] bytes)
        {
            if(bytes.length > StreamPacket.MAX_DATAGRAM_BYTES || !grant.matches(confirmation))
                throw new IllegalArgumentException("Invalid local envelope");
            this.grant = grant;
            this.confirmation = confirmation;
            this.bytes = bytes.clone();
        }

        public RoutingService.ClientGrant grant()

        {

            return grant;

        }
        public Route.Confirmation confirmation()
        {
            return confirmation;
        }
        public byte[] bytes() { return bytes.clone(); }
    }

    @FunctionalInterface
    public interface CachedAddressLookup {
        Optional<List<InetAddress>> cachedAddresses(String host);
    }

    private record FrameKey(UUID streamId, UUID epoch) { }

    private record Pending(UUID streamId, UUID epoch, byte[] datagram) { }

    private static final class FrameFragments {
        private final long frameLength;
        private final long mediaTimeUs;
        private final int count;
        private final BitSet received;

        private FrameFragments(StreamPacket packet) {
            frameLength = packet.frameLength();
            mediaTimeUs = packet.mediaTimeUs();
            count = packet.fragmentCount();
            received = new BitSet(count);
        }
    }

    private static final class StreamWindow {
        private long highWater = -1;
        private final Map<Long, FrameFragments> frames = new HashMap<>();
    }

    private static final class MutableMetrics {
        private final AtomicLong accepted = new AtomicLong();
        private final AtomicLong sent = new AtomicLong();
        private final AtomicLong localDelivered = new AtomicLong();
        private final Map<DiscardReason, AtomicLong> discarded = new ConcurrentHashMap<>();

        private void discard(DiscardReason reason) {
            discarded.computeIfAbsent(reason, ignored -> new AtomicLong()).incrementAndGet();
        }

        private ForwardingMetrics snapshot() {
            var copy = new LinkedHashMap<DiscardReason, Long>();
            discarded.forEach((reason, count) -> copy.put(reason, count.get()));
            return new ForwardingMetrics(accepted.get(), sent.get(), localDelivered.get(), copy);
        }
    }

    private final Supplier<RoutingService.Snapshot> snapshots;
    private final DatagramSender sender;
    private final LocalDeliveryPort localDelivery;
    private TrustedLocalDeliveryPort trustedLocalDelivery;
    private final CachedAddressLookup addressLookup;
    private final int egressCapacity;
    private final LongSupplier clock;
    private final Object lifecycle = new Object();
    private final Object dedupLock = new Object();
    private final Object egressLock = new Object();
    private final Map<FrameKey, StreamWindow> windows = new HashMap<>();
    private final Map<Neighbor.Session, EgressQueue> egress = new HashMap<>();
    private final Set<EgressQueue> allQueues = ConcurrentHashMap.newKeySet();
    private final Map<UUID, MutableMetrics> metrics = new ConcurrentHashMap<>();
    private final Map<DiscardReason, AtomicLong> unattributedDiscards = new ConcurrentHashMap<>();
    private final AtomicReference<Throwable> failure = new AtomicReference<>();
    private final ArrayBlockingQueue<pt.uminho.esr.ott.server.StreamingServer.FrameEmission> localFrames =
            new ArrayBlockingQueue<>(1);
    private final Thread localWorker;
    private volatile boolean closed;

    public StreamForwarder(Supplier<RoutingService.Snapshot> snapshots,
            DatagramSender sender, LocalDeliveryPort localDelivery, int egressCapacity) {
        this(snapshots, sender, localDelivery, egressCapacity, System::nanoTime, host -> Optional.empty());
    }

    public StreamForwarder(Supplier<RoutingService.Snapshot> snapshots,
            DatagramSender sender, LocalDeliveryPort localDelivery, int egressCapacity,
            LongSupplier clock) {
        this(snapshots, sender, localDelivery, egressCapacity, clock, host -> Optional.empty());
    }

    public StreamForwarder(Supplier<RoutingService.Snapshot> snapshots,
            DatagramSender sender, LocalDeliveryPort localDelivery, int egressCapacity,
            LongSupplier clock, CachedAddressLookup addressLookup) {
        this.snapshots = Objects.requireNonNull(snapshots, "snapshots");
        this.sender = Objects.requireNonNull(sender, "sender");
        this.localDelivery = Objects.requireNonNull(localDelivery, "localDelivery");
        this.clock = Objects.requireNonNull(clock, "clock");
        this.addressLookup = Objects.requireNonNull(addressLookup, "addressLookup");
        if (egressCapacity < 1 || egressCapacity > 256)
            throw new IllegalArgumentException("egressCapacity must be in 1..256");
        this.egressCapacity = egressCapacity;
        localWorker = new Thread(this::localFrameLoop, "ott-video-local-source");
        localWorker.setDaemon(true);
        localWorker.start();
    }

    public static StreamForwarder withTrustedLocalDelivery(Supplier<RoutingService.Snapshot> snapshots,
            DatagramSender sender, TrustedLocalDeliveryPort delivery, int egressCapacity,
            LongSupplier clock, CachedAddressLookup addresses)
    {
        Objects.requireNonNull(delivery);
        var forwarder = new StreamForwarder(snapshots, sender, (stream, bytes) -> false,
                egressCapacity, clock, addresses);
        forwarder.trustedLocalDelivery = delivery;
        return forwarder;
    }

    private boolean deliverLocal(StreamPacket packet, byte[] bytes, Route.Confirmation confirmation,
            RoutingService.Snapshot snapshot)
    {
        if(trustedLocalDelivery == null)
            return localDelivery.deliver(packet.streamId(), bytes.clone());
        var grant = snapshot.clientGrants().get(packet.streamId());
        if(grant == null || !grant.matches(confirmation) || !grant.validAt(snapshot, clock.getAsLong()))
            return false;
        return trustedLocalDelivery.deliver(new LocalDatagram(grant, confirmation, bytes));
    }

    /** Receives one complete UDP datagram and returns whether it entered the forwarding path. */
    public boolean acceptDatagram(byte[] datagram, SocketAddress remoteAddress) {
        if (closed) {
            discardFromUnknown(DiscardReason.CLOSED);
            return false;
        }
        if (failure.get() != null) {
            discardFromUnknown(DiscardReason.INTERNAL_FAILURE);
            return false;
        }
        if (datagram == null || datagram.length > StreamPacket.MAX_DATAGRAM_BYTES
                || !(remoteAddress instanceof InetSocketAddress remote)) {
            discardFromUnknown(DiscardReason.MALFORMED);
            return false;
        }
        final StreamPacket packet;
        try {
            packet = StreamPacket.decode(datagram);
        } catch (ProtocolException invalid) {
            discardFromUnknown(DiscardReason.MALFORMED);
            return false;
        } catch (RuntimeException unexpected) {
            recordFailure(unexpected);
            discardFromUnknown(DiscardReason.INTERNAL_FAILURE);
            throw unexpected;
        }

        try {
            RoutingService.Snapshot snapshot = currentSnapshot();
            Route.Confirmation confirmation = snapshot.forwarding().get(packet.streamId());
            if (confirmation == null) {
                discard(packet.streamId(), DiscardReason.NO_ROUTE);
                pruneEgress(snapshot);
                return false;
            }
            if (!confirmation.serverEpoch().equals(packet.sessionId())) {
                discard(packet.streamId(), DiscardReason.STALE_EPOCH);
                pruneEgress(snapshot);
                return false;
            }
            Optional<Route.Confirmation> visible = visible(confirmation);
            if (visible.isEmpty()) {
                discard(packet.streamId(), DiscardReason.NO_ROUTE);
                pruneEgress(snapshot);
                return false;
            }
            confirmation = visible.orElseThrow();
            if (confirmation.localSource() || confirmation.upstream().isEmpty()
                    || !matches(confirmation.upstream().orElseThrow(), remote)) {
                discard(packet.streamId(), DiscardReason.UNAUTHORIZED_UPSTREAM);
                pruneEgress(snapshot);
                return false;
            }
            return forwardValidated(packet, datagram.clone(), confirmation, snapshot);
        } catch (RuntimeException unexpected) {
            recordFailure(unexpected);
            discard(packet.streamId(), DiscardReason.INTERNAL_FAILURE);
            throw unexpected;
        }
    }

    /** Injects one locally emitted frame without pretending it arrived from a UDP peer. */
    public boolean injectLocalFrame(pt.uminho.esr.ott.server.StreamingServer.FrameEmission emission) {
        Objects.requireNonNull(emission, "emission");
        if (closed) {
            discard(emission.streamId(), DiscardReason.CLOSED);
            return false;
        }
        if (failure.get() != null) {
            discard(emission.streamId(), DiscardReason.INTERNAL_FAILURE);
            return false;
        }
        if (emission.length() < 1 || emission.length() > StreamPacket.MAX_FRAME_BYTES) {
            discard(emission.streamId(), DiscardReason.MALFORMED);
            return false;
        }
        var owned = new pt.uminho.esr.ott.server.StreamingServer.FrameEmission(
                emission.streamId(), emission.serverEpoch(), emission.frameSeq(), emission.timestampNanos(),
                emission.length(), emission.jpegBytes().clone(), emission.confirmation());
        if (!localFrames.offer(owned)) {
            discard(emission.streamId(), DiscardReason.LOCAL_SOURCE_QUEUE_FULL);
            return false;
        }
        return true;
    }

    private void processLocalFrame(pt.uminho.esr.ott.server.StreamingServer.FrameEmission emission) {
        RoutingService.Snapshot snapshot = currentSnapshot();
        Route.Confirmation current = snapshot.forwarding().get(emission.streamId());
        if (current == null || !current.localSource()
                || !current.serverEpoch().equals(emission.serverEpoch())
                || !emission.confirmation().localSource()
                || !emission.confirmation().streamId().equals(emission.streamId())
                || !emission.confirmation().serverEpoch().equals(emission.serverEpoch())
                || !emission.confirmation().serverId().equals(current.serverId())) {
            discard(emission.streamId(), DiscardReason.LOCAL_SOURCE_UNAUTHORIZED);
            pruneEgress(snapshot);
            return;
        }
        Optional<Route.Confirmation> visible = visible(current);
        if (visible.isEmpty()) {
            discard(emission.streamId(), DiscardReason.NO_ROUTE);
            pruneEgress(snapshot);
            return;
        }

        List<StreamPacket> fragments;
        try {
            fragments = StreamPacket.fragment(emission.streamId(), emission.serverEpoch(),
                    emission.frameSeq(), emission.timestampNanos() / 1_000L, emission.jpegBytes());
        } catch (IllegalArgumentException invalid) {
            discard(emission.streamId(), DiscardReason.MALFORMED);
            return;
        }
        for (StreamPacket packet : fragments) {
            snapshot = currentSnapshot();
            current = snapshot.forwarding().get(emission.streamId());
            if (current == null || !current.localSource()
                    || !current.serverEpoch().equals(emission.serverEpoch())) {
                discard(emission.streamId(), DiscardReason.LOCAL_SOURCE_UNAUTHORIZED);
                pruneEgress(snapshot);
                break;
            }
            visible = visible(current);
            if (visible.isEmpty()) {
                discard(emission.streamId(), DiscardReason.NO_ROUTE);
                pruneEgress(snapshot);
                break;
            }
            final byte[] wire;
            try {
                wire = StreamPacket.encode(packet);
            } catch (ProtocolException unexpected) {
                recordFailure(unexpected);
                discard(packet.streamId(), DiscardReason.INTERNAL_FAILURE);
                return;
            }
            forwardValidated(packet, wire, visible.orElseThrow(), snapshot);
        }
    }

    public ForwardingMetrics metricsSnapshot(UUID streamId) {
        Objects.requireNonNull(streamId, "streamId");
        MutableMetrics value = metrics.get(streamId);
        return value == null ? new ForwardingMetrics(0, 0, 0, Map.of()) : value.snapshot();
    }

    public Map<DiscardReason, Long> unattributedDiscardsSnapshot() {
        var copy = new LinkedHashMap<DiscardReason, Long>();
        unattributedDiscards.forEach((reason, count) -> copy.put(reason, count.get()));
        return Map.copyOf(copy);
    }

    public Optional<Throwable> failure() {
        return Optional.ofNullable(failure.get());
    }

    /** Prevents new work and wakes all per-session drain workers. */
    public void requestShutdown() {
        List<EgressQueue> queues;
        synchronized (lifecycle) {
            if (closed) return;
            closed = true;
        }
        synchronized (egressLock) {
            queues = new ArrayList<>(egress.values());
            egress.clear();
        }
        while (!localFrames.isEmpty()) {
            var pending = localFrames.poll();
            if (pending != null) discard(pending.streamId(), DiscardReason.CLOSED);
        }
        localWorker.interrupt();
        queues.forEach(queue -> queue.requestStop(DiscardReason.CLOSED));
    }

    public boolean awaitTermination(Duration budget) {
        Objects.requireNonNull(budget, "budget");
        if (budget.isNegative()) throw new IllegalArgumentException("Negative shutdown budget");
        long deadline = System.nanoTime() + budget.toNanos();
        boolean localDone = join(localWorker, deadline);
        List<EgressQueue> queues;
        queues = new ArrayList<>(allQueues);
        boolean terminated = localDone;
        for (EgressQueue queue : queues) {
            long remaining = deadline - System.nanoTime();
            if (remaining <= 0) return false;
            terminated &= queue.awaitTermination(Duration.ofNanos(remaining));
        }
        return terminated;
    }

    @Override
    public void close() {
        requestShutdown();
        awaitTermination(Duration.ofSeconds(3));
    }

    private boolean forwardValidated(StreamPacket packet, byte[] datagram,
            Route.Confirmation confirmation, RoutingService.Snapshot snapshot) {
        if (closed) {
            discard(packet.streamId(), DiscardReason.CLOSED);
            return false;
        }
        if (failure.get() != null) {
            discard(packet.streamId(), DiscardReason.INTERNAL_FAILURE);
            return false;
        }
        if (!confirmation.streamId().equals(packet.streamId())
                || !confirmation.serverEpoch().equals(packet.sessionId())) {
            discard(packet.streamId(), DiscardReason.STALE_EPOCH);
            return false;
        }
        if (!markUnique(packet)) return false;

        MutableMetrics counts = metrics.computeIfAbsent(packet.streamId(), ignored -> new MutableMetrics());
        counts.accepted.incrementAndGet();
        boolean accepted = false;
        if (!confirmation.localConsumers().isEmpty()) {
            try {
                if (deliverLocal(packet, datagram, confirmation, snapshot)) {
                    counts.localDelivered.incrementAndGet();
                    accepted = true;
                } else {
                    counts.discard(DiscardReason.LOCAL_DELIVERY_FAILED);
                }
            } catch (RuntimeException failure) {
                counts.discard(DiscardReason.LOCAL_DELIVERY_FAILED);
                recordFailure(failure);
            }
        }
        for (Subscription subscription : confirmation.downstreams().values()) {
            EgressQueue queue = queueFor(subscription.child());
            if (queue == null) {
                discard(packet.streamId(), closed ? DiscardReason.CLOSED : DiscardReason.INTERNAL_FAILURE);
            } else if (queue.offer(new Pending(packet.streamId(), packet.sessionId(), datagram.clone()))) {
                accepted = true;
            }
        }
        pruneEgress(snapshot);
        return accepted;
    }

    private boolean markUnique(StreamPacket packet) {
        synchronized (dedupLock) {
            UUID streamId = packet.streamId();
            FrameKey key = new FrameKey(streamId, packet.sessionId());
            windows.keySet().removeIf(existing -> existing.streamId().equals(streamId)
                    && !existing.epoch().equals(packet.sessionId()));
            StreamWindow window = windows.computeIfAbsent(key, ignored -> new StreamWindow());
            long sequence = packet.frameSeq();
            if (window.highWater >= 0 && sequence < Math.max(0, window.highWater - (DEDUP_WINDOW_FRAMES - 1L))) {
                discard(streamId, DiscardReason.TOO_OLD);
                return false;
            }
            if (sequence > window.highWater) {
                window.highWater = sequence;
                long firstRetained = Math.max(0, sequence - (DEDUP_WINDOW_FRAMES - 1L));
                window.frames.keySet().removeIf(old -> old < firstRetained);
            }
            FrameFragments frame = window.frames.computeIfAbsent(sequence,
                    ignored -> new FrameFragments(packet));
            if (frame.frameLength != packet.frameLength() || frame.mediaTimeUs != packet.mediaTimeUs()
                    || frame.count != packet.fragmentCount()) {
                discard(streamId, DiscardReason.INCONSISTENT_FRAME);
                return false;
            }
            if (frame.received.get(packet.fragmentIndex())) {
                discard(streamId, DiscardReason.DUPLICATE);
                return false;
            }
            frame.received.set(packet.fragmentIndex());
            return true;
        }
    }

    private EgressQueue queueFor(Neighbor.Session session) {
        synchronized (lifecycle) {
            if (closed) return null;
            synchronized (egressLock) {
                return egress.computeIfAbsent(session, binding -> {
                    EgressQueue queue = new EgressQueue(binding);
                    allQueues.add(queue);
                    return queue;
                });
            }
        }
    }

    private void pruneEgress(RoutingService.Snapshot snapshot) {
        long now = clock.getAsLong();
        Set<Neighbor.Session> active = new HashSet<>();
        for (Route.Confirmation confirmation : snapshot.forwarding().values()) {
            visible(confirmation, now).ifPresent(current ->
                    current.downstreams().values().forEach(child -> active.add(child.child())));
        }
        synchronized (dedupLock) {
            windows.keySet().removeIf(key -> {
                Route.Confirmation current = snapshot.forwarding().get(key.streamId());
                return current != null && !current.serverEpoch().equals(key.epoch());
            });
        }
        List<EgressQueue> obsolete = new ArrayList<>();
        synchronized (egressLock) {
            egress.entrySet().removeIf(entry -> {
                if (active.contains(entry.getKey())) return false;
                obsolete.add(entry.getValue());
                return true;
            });
        }
        obsolete.forEach(queue -> queue.requestStop(DiscardReason.STALE_DOWNSTREAM));
    }

    private boolean isCurrentDownstream(UUID streamId, UUID epoch, Neighbor.Session session) {
        Route.Confirmation confirmation = currentSnapshot().forwarding().get(streamId);
        if (confirmation == null || !confirmation.serverEpoch().equals(epoch)) return false;
        Optional<Route.Confirmation> visible = visible(confirmation);
        if (visible.isEmpty()) return false;
        Subscription subscription = visible.orElseThrow().downstreams().get(session.nodeId());
        return subscription != null && subscription.child().equals(session)
                && subscription.serverEpoch().equals(epoch);
    }

    private RoutingService.Snapshot currentSnapshot() {
        try {
            return Objects.requireNonNull(snapshots.get(), "Snapshot provider returned null");
        } catch (RuntimeException unavailable) {
            recordFailure(unavailable);
            throw unavailable;
        }
    }

    private Optional<Route.Confirmation> visible(Route.Confirmation confirmation) {
        return visible(confirmation, clock.getAsLong());
    }

    private Optional<Route.Confirmation> visible(Route.Confirmation confirmation, long now) {
        try {
            return confirmation.visibleAt(now);
        } catch (RuntimeException unexpected) {
            recordFailure(unexpected);
            throw unexpected;
        }
    }

    private boolean matches(Neighbor.Session session, InetSocketAddress remote) {
        ControlMessage.Endpoint endpoint = session.endpoint();
        if (remote.getPort() != endpoint.dataPort() || remote.getAddress() == null) return false;
        return addressLookup.cachedAddresses(endpoint.host())
                .map(addresses -> addresses.contains(remote.getAddress()))
                .orElse(false);
    }

    private void discard(UUID streamId, DiscardReason reason) {
        metrics.computeIfAbsent(streamId, ignored -> new MutableMetrics()).discard(reason);
    }

    private void discardFromUnknown(DiscardReason reason) {
        unattributedDiscards.computeIfAbsent(reason, ignored -> new AtomicLong()).incrementAndGet();
    }

    private void recordFailure(Throwable cause) {
        failure.compareAndSet(null, Objects.requireNonNull(cause, "cause"));
    }

    private void localFrameLoop() {
        while (!closed) {
            pt.uminho.esr.ott.server.StreamingServer.FrameEmission emission = null;
            try {
                emission = localFrames.take();
                if (!closed) processLocalFrame(emission);
                else discard(emission.streamId(), DiscardReason.CLOSED);
            } catch (InterruptedException interrupted) {
                if (closed) return;
                recordFailure(interrupted);
                if (emission != null) discard(emission.streamId(), DiscardReason.INTERNAL_FAILURE);
                return;
            } catch (RuntimeException unexpected) {
                recordFailure(unexpected);
                if (emission != null) discard(emission.streamId(), DiscardReason.INTERNAL_FAILURE);
                return;
            }
        }
    }

    private static boolean join(Thread thread, long deadline) {
        long remaining = deadline - System.nanoTime();
        if (remaining <= 0) return !thread.isAlive();
        try {
            thread.join(remaining / 1_000_000L, (int) (remaining % 1_000_000L));
            return !thread.isAlive();
        } catch (InterruptedException interrupted) {
            Thread.currentThread().interrupt();
            return false;
        }
    }

    private final class EgressQueue {
        private final Neighbor.Session session;
        private final Object monitor = new Object();
        private final ArrayDeque<Pending> items = new ArrayDeque<>();
        private final Thread worker;
        private boolean stopping;

        private EgressQueue(Neighbor.Session session) {
            this.session = session;
            worker = new Thread(this::drain, "ott-video-egress-" + session.nodeId());
            worker.setDaemon(true);
            worker.start();
        }

        private boolean offer(Pending item) {
            synchronized (monitor) {
                if (stopping || closed) {
                    discard(item.streamId(), DiscardReason.CLOSED);
                    return false;
                }
                if (items.size() == egressCapacity) {
                    Pending removed = items.removeFirst();
                    discard(removed.streamId(), DiscardReason.QUEUE_FULL);
                }
                items.addLast(item);
                monitor.notifyAll();
                return true;
            }
        }

        private void requestStop(DiscardReason reason) {
            synchronized (monitor) {
                if (stopping) return;
                stopping = true;
                while (!items.isEmpty()) discard(items.removeFirst().streamId(), reason);
                monitor.notifyAll();
            }
            worker.interrupt();
        }

        private void drain() {
            try {
                drainLoop();
            } catch (RuntimeException unexpected) {
                recordFailure(unexpected);
                requestStop(DiscardReason.INTERNAL_FAILURE);
            } finally {
                allQueues.remove(this);
            }
        }

        private void drainLoop() {
            while (true) {
                Pending item;
                synchronized (monitor) {
                    while (items.isEmpty() && !stopping) {
                        try {
                            monitor.wait();
                        } catch (InterruptedException interrupted) {
                            if (stopping) return;
                            throw new IllegalStateException("Unexpected egress worker interruption", interrupted);
                        }
                    }
                    if (stopping) return;
                    item = items.removeFirst();
                }
                try {
                    if (!isCurrentDownstream(item.streamId(), item.epoch(), session)) {
                        discard(item.streamId(), DiscardReason.STALE_DOWNSTREAM);
                        continue;
                    }
                    if (sender.send(session, item.datagram())) {
                        metrics.computeIfAbsent(item.streamId(), ignored -> new MutableMetrics())
                                .sent.incrementAndGet();
                    } else {
                        discard(item.streamId(), DiscardReason.SEND_FAILED);
                    }
                } catch (RuntimeException unexpected) {
                    recordFailure(unexpected);
                    discard(item.streamId(), DiscardReason.INTERNAL_FAILURE);
                    requestStop(DiscardReason.INTERNAL_FAILURE);
                    return;
                }
            }
        }

        private boolean awaitTermination(Duration budget) {
            try {
                long nanos = budget.toNanos();
                if (nanos <= 0) return !worker.isAlive();
                long millis = nanos / 1_000_000L;
                int extraNanos = (int) (nanos % 1_000_000L);
                worker.join(millis, extraNanos);
                return !worker.isAlive();
            } catch (InterruptedException interrupted) {
                Thread.currentThread().interrupt();
                return false;
            }
        }
    }
}
