package pt.uminho.esr.ott.transport;

import java.io.IOException;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.SocketAddress;
import java.net.UnknownHostException;
import java.nio.ByteBuffer;
import java.nio.channels.DatagramChannel;
import java.nio.channels.ClosedSelectorException;
import java.nio.channels.SelectionKey;
import java.nio.channels.Selector;
import java.time.Duration;
import java.util.Arrays;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Objects;
import java.util.Optional;
import java.util.Set;
import java.util.concurrent.Delayed;
import java.util.concurrent.DelayQueue;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.RejectedExecutionException;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicReference;
import java.util.concurrent.ThreadLocalRandom;
import java.util.function.LongSupplier;
import pt.uminho.esr.ott.overlay.Neighbor;
import pt.uminho.esr.ott.protocol.ControlMessage;
import pt.uminho.esr.ott.streaming.StreamPacket;

/** Non-blocking UDP transport dedicated to opaque OTT1 video datagrams. */
public final class UdpTransport implements AutoCloseable {
    private static final int MAX_CACHED_HOSTS = 256;
    private static final long ADDRESS_CACHE_TTL_NANOS = TimeUnit.SECONDS.toNanos(60);
    private static final long ADDRESS_CACHE_REFRESH_LEAD_NANOS = TimeUnit.SECONDS.toNanos(1);
    private static final long FIRST_RETRY_MILLIS = 500;
    private static final long SECOND_RETRY_MILLIS = 1_000;
    private static final long HOST_COOLDOWN_NANOS = TimeUnit.SECONDS.toNanos(5);
    private static final long MAX_RETRY_MILLIS = TimeUnit.SECONDS.toMillis(5);

    @FunctionalInterface
    public interface DatagramHandler {
        void received(byte[] datagram, InetSocketAddress remoteAddress);
    }

    @FunctionalInterface
    interface HostResolver {
        InetAddress[] resolve(String host) throws IOException;
    }

    private record CachedResolution(List<InetAddress> addresses, long expiresAtNanos) {
        private long remainingNanos(long now) {
            return expiresAtNanos - now;
        }
    }

    private static final class HostAddresses {
        // guarded by this entry's monitor; true while queued or being resolved
        private boolean active;
        private volatile CachedResolution resolution;
        private volatile Throwable error;
        private int failuresInCycle;
        private ResolutionTask queuedTask;
    }

    private static final class ResolutionTask implements Delayed {
        private final String host;
        private final HostAddresses entry;
        private final long dueAtNanos;
        private final boolean startsNewCycle;

        private ResolutionTask(String host, HostAddresses entry, long dueAtNanos, boolean startsNewCycle) {
            this.host = host;
            this.entry = entry;
            this.dueAtNanos = dueAtNanos;
            this.startsNewCycle = startsNewCycle;
        }

        @Override
        public long getDelay(TimeUnit unit) {
            return unit.convert(dueAtNanos - System.nanoTime(), TimeUnit.NANOSECONDS);
        }

        @Override
        public int compareTo(Delayed other) {
            return Long.compare(dueAtNanos, ((ResolutionTask) other).dueAtNanos);
        }
    }

    private final DatagramChannel channel;
    private final Selector selector;
    private final InetSocketAddress localAddress;
    private final DatagramHandler handler;
    private final HostResolver hostResolver;
    private final LongSupplier cacheClock;
    private final Duration shutdownTimeout;
    private final AtomicReference<Throwable> failure = new AtomicReference<>();
    private final ConcurrentHashMap<String, HostAddresses> addressCache = new ConcurrentHashMap<>();
    private final Object addressCacheLock = new Object();
    // At most one task per cached host is allowed, so this queue is bounded by MAX_CACHED_HOSTS.
    private final DelayQueue<ResolutionTask> resolutionQueue = new DelayQueue<>();
    private final Thread receiver;
    private final Thread resolver;
    private volatile boolean stopping;

    public UdpTransport(String advertisedHost, int dataPort, DatagramHandler handler) throws IOException {
        this(advertisedHost, dataPort, handler, Duration.ofSeconds(3), InetAddress::getAllByName);
    }

    public UdpTransport(String advertisedHost, int dataPort, DatagramHandler handler,
            Duration shutdownTimeout) throws IOException {
        this(advertisedHost, dataPort, handler, shutdownTimeout, InetAddress::getAllByName);
    }

    UdpTransport(String advertisedHost, int dataPort, DatagramHandler handler,
            Duration shutdownTimeout, HostResolver hostResolver) throws IOException {
        this(advertisedHost, dataPort, handler, shutdownTimeout, hostResolver, System::nanoTime);
    }

    UdpTransport(String advertisedHost, int dataPort, DatagramHandler handler,
            Duration shutdownTimeout, HostResolver hostResolver, LongSupplier cacheClock) throws IOException {
        Objects.requireNonNull(advertisedHost, "advertisedHost");
        this.handler = Objects.requireNonNull(handler, "handler");
        this.shutdownTimeout = Objects.requireNonNull(shutdownTimeout, "shutdownTimeout");
        this.hostResolver = Objects.requireNonNull(hostResolver, "hostResolver");
        this.cacheClock = Objects.requireNonNull(cacheClock, "cacheClock");
        if (advertisedHost.isBlank() || dataPort < 1 || dataPort > 65535
                || shutdownTimeout.isNegative()) {
            throw new IllegalArgumentException("Invalid UDP bind or shutdown options");
        }

        InetAddress bindAddress = InetAddress.getByName(advertisedHost);
        DatagramChannel openedChannel = DatagramChannel.open();
        final Selector openedSelector;
        try {
            openedSelector = Selector.open();
        } catch (IOException | RuntimeException error) {
            openedChannel.close();
            throw error;
        }
        channel = openedChannel;
        selector = openedSelector;
        try {
            channel.configureBlocking(false);
            channel.bind(new InetSocketAddress(bindAddress, dataPort));
            localAddress = (InetSocketAddress) channel.getLocalAddress();
            channel.register(selector, SelectionKey.OP_READ);
        } catch (IOException | RuntimeException error) {
            channel.close();
            selector.close();
            throw error;
        }

        resolver = new Thread(this::resolveLoop, "ott-video-dns-resolver");
        receiver = new Thread(this::receiveLoop, "ott-video-udp-receive");
        resolver.setDaemon(true);
        receiver.setDaemon(true);
        resolver.start();
        receiver.start();
    }

    public InetSocketAddress localAddress() {
        return localAddress;
    }

    /** Schedules hostname resolution away from packet ingress and send threads. */
    public void preResolveHost(String host) {
        preResolveHost(host, 0);
    }

    private void preResolveHost(String host, long refreshLeadNanos) {
        if (stopping) return;
        final String key;
        try {
            key = hostKey(host);
        } catch (RuntimeException invalidHost) {
            reportFailure(invalidHost);
            return;
        }

        HostAddresses entry = addressCache.get(key);
        if (entry == null) {
            synchronized (addressCacheLock) {
                entry = addressCache.get(key);
                if (entry == null) {
                    evictExpiredHosts(cacheClock.getAsLong());
                    if (addressCache.size() >= MAX_CACHED_HOSTS) {
                        reportFailure(new RejectedExecutionException("UDP host address cache is full"));
                        return;
                    }
                    entry = new HostAddresses();
                    addressCache.put(key, entry);
                }
            }
        }

        synchronized (entry) {
            if (addressCache.get(key) != entry || entry.active) return;
            CachedResolution resolution = entry.resolution;
            if (resolution != null && resolution.remainingNanos(cacheClock.getAsLong()) > refreshLeadNanos) return;
            entry.active = true;
            ResolutionTask task = new ResolutionTask(key, entry, System.nanoTime(), false);
            entry.queuedTask = task;
            resolutionQueue.offer(task);
        }
    }

    /**
     * Reconciles cached work with the current routing snapshot. Removed hosts lose queued
     * retries and any in-flight result is ignored. Active hosts renew before expiry
     * and retain their retry state.
     */
    public void refreshActiveHosts(Set<String> activeHosts) {
        Objects.requireNonNull(activeHosts, "activeHosts");
        Set<String> activeKeys = new HashSet<>();
        for (String host : activeHosts) activeKeys.add(hostKey(host));
        synchronized (addressCacheLock) {
            addressCache.forEach((host, entry) -> {
                if (!activeKeys.contains(host) && addressCache.remove(host, entry)) {
                    synchronized (entry) {
                        if (entry.queuedTask != null) resolutionQueue.remove(entry.queuedTask);
                        entry.queuedTask = null;
                        entry.active = false;
                    }
                }
            });
        }
        activeKeys.forEach(host -> preResolveHost(host, ADDRESS_CACHE_REFRESH_LEAD_NANOS));
    }

    /** Returns only a fresh cached result; misses fail closed until routing warmup resolves the host. */
    public Optional<List<InetAddress>> cachedAddresses(String host) {
        if (stopping || failure.get() != null) return Optional.empty();
        final String key;
        try {
            key = hostKey(host);
        } catch (RuntimeException invalidHost) {
            reportFailure(invalidHost);
            return Optional.empty();
        }
        HostAddresses entry = addressCache.get(key);
        if (entry != null) {
            CachedResolution resolution = entry.resolution;
            if (resolution != null && resolution.remainingNanos(cacheClock.getAsLong()) > 0)
                return Optional.of(resolution.addresses());
        }
        return Optional.empty();
    }

    /** Returns the latest per-host DNS error without making it a transport-wide failure. */
    public Optional<Throwable> addressFailure(String host) {
        HostAddresses entry = addressCache.get(hostKey(host));
        return entry == null ? Optional.empty() : Optional.ofNullable(entry.error);
    }

    /** Surfaces resolver infrastructure failures through the application service. */
    public void reportFailure(Throwable cause) {
        failure.compareAndSet(null, Objects.requireNonNull(cause, "cause"));
    }

    /** Sends exactly one OTT1 datagram; returns false when it could not be sent immediately. */
    public boolean send(Neighbor.Session session, byte[] datagram) {
        Objects.requireNonNull(session, "session");
        if (stopping || failure.get() != null || datagram == null || datagram.length < StreamPacket.HEADER_BYTES + 1
                || datagram.length > StreamPacket.MAX_DATAGRAM_BYTES) {
            return false;
        }
        ControlMessage.Endpoint endpoint = session.endpoint();
        Optional<List<InetAddress>> resolved = cachedAddresses(endpoint.host());
        if (resolved.isEmpty()) return false;
        for (InetAddress address : resolved.orElseThrow()) {
            try {
                int sent = channel.send(ByteBuffer.wrap(datagram),
                        new InetSocketAddress(address, endpoint.dataPort()));
                if (sent == datagram.length) return true;
            } catch (IOException unavailable) {
                // Try another already-resolved address; never resolve on this send worker.
            } catch (RuntimeException unexpected) {
                reportFailure(unexpected);
                return false;
            }
        }
        return false;
    }

    public Optional<Throwable> failure() {
        return Optional.ofNullable(failure.get());
    }

    public void requestShutdown() {
        stopping = true;
        resolver.interrupt();
        try {
            selector.wakeup();
        } catch (ClosedSelectorException alreadyClosed) {
            // The receiver may have closed the selector after failing; still close the channel below.
        } catch (RuntimeException wakeupFailure) {
            failure.compareAndSet(null, wakeupFailure);
        }
        try {
            channel.close();
        } catch (IOException closeFailure) {
            failure.compareAndSet(null, closeFailure);
        }
    }

    public boolean awaitTermination(Duration budget) {
        Objects.requireNonNull(budget, "budget");
        if (budget.isNegative()) throw new IllegalArgumentException("Negative shutdown budget");
        long deadline = System.nanoTime() + budget.toNanos();
        boolean receiverDone = join(receiver, deadline);
        boolean resolverDone = join(resolver, deadline);
        return receiverDone && resolverDone;
    }

    @Override
    public void close() {
        requestShutdown();
        awaitTermination(shutdownTimeout);
    }

    private void receiveLoop() {
        ByteBuffer receiveBuffer = ByteBuffer.allocate(StreamPacket.MAX_DATAGRAM_BYTES + 1);
        try {
            while (!stopping) {
                selector.select(250);
                if (stopping) break;
                Iterator<SelectionKey> selected = selector.selectedKeys().iterator();
                while (selected.hasNext()) {
                    SelectionKey key = selected.next();
                    selected.remove();
                    if (!key.isValid() || !key.isReadable()) continue;
                    while (!stopping) {
                        receiveBuffer.clear();
                        SocketAddress remote = channel.receive(receiveBuffer);
                        if (remote == null) break;
                        int length = receiveBuffer.position();
                        if (length < StreamPacket.HEADER_BYTES + 1
                                || length > StreamPacket.MAX_DATAGRAM_BYTES
                                || !(remote instanceof InetSocketAddress inetRemote)) {
                            continue;
                        }
                        byte[] datagram = new byte[length];
                        receiveBuffer.flip();
                        receiveBuffer.get(datagram);
                        handler.received(datagram, inetRemote);
                    }
                }
            }
        } catch (IOException error) {
            if (!stopping) failure.compareAndSet(null, error);
        } catch (RuntimeException unexpected) {
            if (!stopping) failure.compareAndSet(null, unexpected);
            stopping = true;
        } finally {
            try {
                selector.close();
            } catch (IOException closeFailure) {
                failure.compareAndSet(null, closeFailure);
            }
        }
    }

    private void resolveLoop() {
        while (!stopping) {
            final ResolutionTask task;
            try {
                task = resolutionQueue.take();
            } catch (InterruptedException interrupted) {
                if (stopping) return;
                reportFailure(interrupted);
                return;
            }

            synchronized (task.entry) {
                if (task.entry.queuedTask == task) task.entry.queuedTask = null;
                if (!task.entry.active || addressCache.get(task.host) != task.entry) {
                    task.entry.active = false;
                    continue;
                }
            }

            try {
                synchronized (task.entry) {
                    if (task.startsNewCycle) task.entry.failuresInCycle = 0;
                }

                final InetAddress[] found;
                try {
                    found = hostResolver.resolve(task.host);
                } catch (IOException | RuntimeException hostFailure) {
                    recordHostResolutionFailure(task, hostFailure);
                    continue;
                }
                if (found.length == 0) {
                    recordHostResolutionFailure(task, new UnknownHostException(task.host));
                    continue;
                }

                List<InetAddress> resolved = List.copyOf(Arrays.asList(found));
                synchronized (task.entry) {
                    if (!task.entry.active || addressCache.get(task.host) != task.entry) {
                        task.entry.queuedTask = null;
                        task.entry.active = false;
                        continue;
                    }
                    task.entry.resolution = new CachedResolution(resolved,
                            cacheClock.getAsLong() + ADDRESS_CACHE_TTL_NANOS);
                    task.entry.error = null;
                    task.entry.failuresInCycle = 0;
                    task.entry.queuedTask = null;
                    task.entry.active = false;
                }
            } catch (RuntimeException infrastructureFailure) {
                synchronized (task.entry) {
                    task.entry.queuedTask = null;
                    task.entry.active = false;
                }
                reportFailure(infrastructureFailure);
            }
        }
    }

    private void recordHostResolutionFailure(ResolutionTask task, Throwable hostFailure) {
        synchronized (task.entry) {
            if (!task.entry.active || addressCache.get(task.host) != task.entry) {
                task.entry.queuedTask = null;
                task.entry.active = false;
                return;
            }

            // A failed refresh leaves the previous result subject to its original deadline.
            task.entry.error = hostFailure;
            task.entry.failuresInCycle++;
            long delayNanos;
            boolean startsNewCycle = false;
            if (task.entry.failuresInCycle == 1) {
                delayNanos = retryDelayNanos(FIRST_RETRY_MILLIS);
            } else if (task.entry.failuresInCycle == 2) {
                delayNanos = retryDelayNanos(SECOND_RETRY_MILLIS);
            } else {
                delayNanos = HOST_COOLDOWN_NANOS;
                startsNewCycle = true;
            }
            ResolutionTask retry = new ResolutionTask(task.host, task.entry,
                    System.nanoTime() + delayNanos, startsNewCycle);
            task.entry.queuedTask = retry;
            resolutionQueue.offer(retry);
        }
    }

    private static long retryDelayNanos(long baseMillis) {
        long spreadMillis = baseMillis / 10;
        long jitterMillis = ThreadLocalRandom.current().nextLong(-spreadMillis, spreadMillis + 1);
        long delayMillis = Math.max(1, Math.min(MAX_RETRY_MILLIS, baseMillis + jitterMillis));
        return TimeUnit.MILLISECONDS.toNanos(delayMillis);
    }

    private void evictExpiredHosts(long now) {
        addressCache.entrySet().removeIf(cached -> {
            HostAddresses entry = cached.getValue();
            synchronized (entry) {
                CachedResolution resolution = entry.resolution;
                return !entry.active && resolution != null && resolution.remainingNanos(now) <= 0;
            }
        });
    }

    private static String hostKey(String host) {
        Objects.requireNonNull(host, "host");
        if (host.isBlank() || !host.equals(host.strip()))
            throw new IllegalArgumentException("Invalid UDP peer host");
        return host;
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
}
