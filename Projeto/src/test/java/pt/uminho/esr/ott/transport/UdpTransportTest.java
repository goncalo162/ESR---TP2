package pt.uminho.esr.ott.transport;

import org.junit.jupiter.api.Test;
import pt.uminho.esr.ott.overlay.NodeRole;
import pt.uminho.esr.ott.overlay.Neighbor;
import pt.uminho.esr.ott.protocol.ControlMessage;
import pt.uminho.esr.ott.routing.Route;
import pt.uminho.esr.ott.routing.RoutingService;
import pt.uminho.esr.ott.routing.Subscription;
import pt.uminho.esr.ott.streaming.StreamForwarder;
import pt.uminho.esr.ott.streaming.StreamPacket;

import java.io.IOException;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.UnknownHostException;
import java.nio.channels.DatagramChannel;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.LinkedBlockingQueue;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicLong;
import java.util.concurrent.atomic.AtomicReference;
import java.util.function.BooleanSupplier;

import static org.junit.jupiter.api.Assertions.*;

@org.junit.jupiter.api.Timeout(15)
class UdpTransportTest {
    private static final String UPSTREAM_HOST = "source.example";
    private static final int UPSTREAM_DATA_PORT = 5101;
    private static final long REFRESH_AT = TimeUnit.SECONDS.toNanos(59);
    private static final long EXPIRES_AT = TimeUnit.SECONDS.toNanos(60);

    private static int freeUdpPort() throws Exception {
        try (var channel = DatagramChannel.open()) {
            channel.bind(new InetSocketAddress("127.0.0.1", 0));
            return ((InetSocketAddress) channel.getLocalAddress()).getPort();
        }
    }

    private static Neighbor.Session session(String node, String host, int port) {
        UUID instance = UUID.randomUUID();
        var endpoint = new ControlMessage.Endpoint(node, instance, host, 19000 + port % 100,
                port, NodeRole.CLIENT);
        return new Neighbor.Session(node, instance, UUID.randomUUID(), endpoint);
    }

    private static byte[] datagram(UUID stream, UUID epoch, long frame) throws Exception {
        byte[] payload = new byte[]{(byte) frame};
        return StreamPacket.encode(new StreamPacket(stream, epoch, frame, 1000L,
                1, 0, 1, payload));
    }

    @Test
    void loopbackReceiveAndSendPreserveOtt1BytesAndRemoteEndpoint() throws Exception {
        int receiverPort = freeUdpPort();
        int senderPort = freeUdpPort();
        var received = new CopyOnWriteArrayList<byte[]>();
        var remote = new AtomicReference<InetSocketAddress>();
        try (var receiver = new UdpTransport("127.0.0.1", receiverPort,
                (datagram, address) -> {
                    received.add(datagram.clone());
                    remote.set(address);
                }, Duration.ofSeconds(1));
             var sender = new UdpTransport("127.0.0.1", senderPort,
                     (datagram, address) -> fail("sender unexpectedly received ingress"),
                     Duration.ofSeconds(1))) {
            assertEquals(senderPort, sender.localAddress().getPort());
            sender.preResolveHost("127.0.0.1");
            for (int i = 0; i < 100 && sender.cachedAddresses("127.0.0.1").isEmpty(); i++)
                Thread.sleep(10);

            UUID stream = UUID.randomUUID();
            UUID epoch = UUID.randomUUID();
            byte[] wire = datagram(stream, epoch, 9);
            var target = session("C1", "127.0.0.1", receiverPort);
            assertTrue(sender.send(target, wire));

            long deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(2);
            while (received.isEmpty() && System.nanoTime() < deadline) Thread.sleep(10);
            assertEquals(1, received.size());
            assertArrayEquals(wire, received.getFirst());
            assertNotNull(remote.get());
            assertEquals(receiverPort, receiver.localAddress().getPort());
        }
    }

    @Test
    void datagramLimitsAndInvalidSessionOptionsFailClosed() throws Exception {
        int port = freeUdpPort();
        try (var transport = new UdpTransport("127.0.0.1", port,
                (datagram, address) -> { }, Duration.ofSeconds(1))) {
            var session = session("C1", "127.0.0.1", port);
            assertFalse(transport.send(session, new byte[64]));
            assertFalse(transport.send(session, new byte[1201]));
            assertFalse(transport.send(session, null));
            assertTrue(transport.failure().isEmpty());
        }
        assertThrows(IllegalArgumentException.class,
                () -> new UdpTransport("", port, (datagram, address) -> { }));
        assertThrows(IllegalArgumentException.class,
                () -> new UdpTransport("127.0.0.1", 0, (datagram, address) -> { }));
    }

    @Test
    void refreshAndCloseRemoveWarmupHostsAndTerminateResources() throws Exception {
        int port = freeUdpPort();
        var transport = new UdpTransport("127.0.0.1", port,
                (datagram, address) -> { }, Duration.ofSeconds(1));
        transport.preResolveHost("localhost");
        transport.refreshActiveHosts(java.util.Set.of("localhost"));
        transport.refreshActiveHosts(java.util.Set.of());
        transport.requestShutdown();
        assertTrue(transport.awaitTermination(Duration.ofSeconds(1)));
        transport.close();
        assertTrue(transport.failure().isEmpty());
    }

    @Test
    void dnsRetriesArePerHostAndWarmupCannotBypassCooldown() throws Exception {
        int port = freeUdpPort();
        String host = "retry.example";
        String independentHost = "independent.example";
        var retryCalls = new AtomicInteger();
        var independentCalls = new AtomicInteger();
        var attempts = new CopyOnWriteArrayList<Long>();
        try (var transport = new UdpTransport("127.0.0.1", port,
                (datagram, address) -> { }, Duration.ofSeconds(1), name -> {
                    if (name.equals(host)) {
                        retryCalls.incrementAndGet();
                        attempts.add(System.nanoTime());
                        throw new UnknownHostException(name);
                    }
                    independentCalls.incrementAndGet();
                    return new InetAddress[]{InetAddress.getLoopbackAddress()};
                })) {
            transport.preResolveHost(host);
            assertTrue(awaitCalls(retryCalls, 1, 1_000));
            assertTrue(transport.failure().isEmpty());
            assertTrue(transport.addressFailure(host).isPresent());

            assertTrue(awaitCalls(retryCalls, 2, 1_000));
            assertTrue(attempts.get(1) - attempts.get(0)
                    >= TimeUnit.MILLISECONDS.toNanos(450));
            assertTrue(awaitCalls(retryCalls, 3, 1_700));
            assertTrue(attempts.get(2) - attempts.get(1)
                    >= TimeUnit.MILLISECONDS.toNanos(900));

            transport.refreshActiveHosts(Set.of(host, independentHost));
            long independentDeadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(1);
            while (transport.cachedAddresses(independentHost).isEmpty()
                    && System.nanoTime() < independentDeadline)
                Thread.sleep(5);
            assertTrue(transport.cachedAddresses(independentHost).isPresent());
            assertEquals(1, independentCalls.get(),
                    "One host's cooldown must not delay another host's immediate lookup");
            Thread.sleep(1_000);
            assertEquals(3, retryCalls.get(), "Warmup must not bypass the host cooldown");

            assertTrue(awaitCalls(retryCalls, 4, 5_500));
            assertTrue(attempts.get(3) - attempts.get(2)
                    >= TimeUnit.SECONDS.toNanos(5));
            assertTrue(transport.failure().isEmpty());
            assertEquals(4, retryCalls.get(), "Only one retry cycle should start after cooldown");
        }
    }

    @Test
    void removedHostIgnoresInflightResolutionAndCanBeResolvedWhenReactivated() throws Exception {
        int port = freeUdpPort();
        String host = "stale.example";
        var calls = new AtomicInteger();
        var lookupEntered = new CountDownLatch(1);
        var releaseLookup = new CountDownLatch(1);
        try (var transport = new UdpTransport("127.0.0.1", port,
                (datagram, address) -> { }, Duration.ofSeconds(1), name -> {
                    if (calls.incrementAndGet() == 1) {
                        lookupEntered.countDown();
                        try {
                            assertTrue(releaseLookup.await(2, TimeUnit.SECONDS));
                        } catch (InterruptedException interrupted) {
                            Thread.currentThread().interrupt();
                            throw new UnknownHostException(name);
                        }
                    }
                    return new InetAddress[]{InetAddress.getLoopbackAddress()};
                })) {
            transport.refreshActiveHosts(Set.of(host));
            assertTrue(lookupEntered.await(1, TimeUnit.SECONDS));
            assertTrue(transport.cachedAddresses(host).isEmpty());

            transport.refreshActiveHosts(Set.of());
            releaseLookup.countDown();
            transport.refreshActiveHosts(Set.of(host));

            long deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(1);
            while (transport.cachedAddresses(host).isEmpty() && System.nanoTime() < deadline)
                Thread.sleep(5);
            assertTrue(transport.cachedAddresses(host).isPresent());
            assertEquals(2, calls.get(), "The removed lookup must not satisfy the new host entry");
            assertTrue(transport.failure().isEmpty());
        } finally {
            releaseLookup.countDown();
        }
    }

    @Test
    void activeUpstreamKeepsForwardingAcrossOriginalCacheExpiry() throws Exception {
        var clock = new AtomicLong();
        var source = InetAddress.getByName("127.0.0.1");
        var retired = InetAddress.getByName("127.0.0.2");
        var added = InetAddress.getByName("127.0.0.3");
        var calls = new AtomicInteger();
        try (var transport = controlledTransport(clock, host -> calls.incrementAndGet() == 1
                     ? new InetAddress[]{source, retired} : new InetAddress[]{source, added});
             var path = new ActivePath(transport, clock)) {
            transport.refreshActiveHosts(Set.of(UPSTREAM_HOST));
            assertTrue(await(() -> transport.cachedAddresses(UPSTREAM_HOST).equals(Optional.of(List.of(source, retired)))));

            clock.set(REFRESH_AT);
            transport.refreshActiveHosts(Set.of(UPSTREAM_HOST));
            boolean renewed = await(() -> transport.cachedAddresses(UPSTREAM_HOST)
                    .equals(Optional.of(List.of(source, added))));

            clock.set(EXPIRES_AT - 1);
            path.assertForwarded(1, source);
            clock.set(EXPIRES_AT);
            byte[] atExpiry = path.wire(2);
            boolean accepted = path.receive(atExpiry, source, UPSTREAM_DATA_PORT);
            assertTrue(accepted, () -> "Original TTL boundary: renewed=" + renewed + ", resolveCalls=" + calls.get()
                    + ", unauthorized=" + path.unauthorized() + ", queuedSends=" + path.sent.size());
            path.assertSent(atExpiry);
            assertTrue(renewed, "Refresh must publish before the original expiry");
            assertEquals(2, calls.get());
            assertEquals(0, path.unauthorized());

            assertFalse(path.receive(path.wire(3), retired, UPSTREAM_DATA_PORT));
            assertFalse(path.receive(path.wire(4), source, UPSTREAM_DATA_PORT + 1));
            assertEquals(2, path.unauthorized());
            assertTrue(path.sent.isEmpty());
            path.assertForwarded(5, added);

            long renewedExpiry = REFRESH_AT + EXPIRES_AT;
            clock.set(renewedExpiry - 1);
            assertTrue(transport.cachedAddresses(UPSTREAM_HOST).isPresent());
            clock.set(renewedExpiry);
            assertTrue(transport.cachedAddresses(UPSTREAM_HOST).isEmpty());
        }
    }

    @Test
    void delayedRenewalKeepsTheOriginalHardExpiryAndDoesNotDuplicateWork() throws Exception {
        var clock = new AtomicLong();
        var original = InetAddress.getByName("127.0.0.1");
        var replacement = InetAddress.getByName("127.0.0.2");
        var calls = new AtomicInteger();
        var renewalEntered = new CountDownLatch(1);
        var releaseRenewal = new CountDownLatch(1);
        try (var transport = controlledTransport(clock, host -> {
                 if (!host.equals(UPSTREAM_HOST)) return new InetAddress[]{original};
                 if (calls.incrementAndGet() == 1) return new InetAddress[]{original};
                 renewalEntered.countDown();
                 awaitRelease(releaseRenewal);
                 return new InetAddress[]{replacement};
             });
             var path = new ActivePath(transport, clock)) {
            try {
                transport.refreshActiveHosts(Set.of(UPSTREAM_HOST));
                assertTrue(await(() -> transport.cachedAddresses(UPSTREAM_HOST).isPresent()));
                clock.set(REFRESH_AT);
                transport.refreshActiveHosts(Set.of(UPSTREAM_HOST));
                assertTrue(renewalEntered.await(1, TimeUnit.SECONDS));

                clock.set(EXPIRES_AT - 1);
                transport.refreshActiveHosts(Set.of(UPSTREAM_HOST));
                path.assertForwarded(1, original);
                clock.set(EXPIRES_AT);
                transport.refreshActiveHosts(Set.of(UPSTREAM_HOST));
                assertFalse(path.receive(path.wire(2), original, UPSTREAM_DATA_PORT));
                assertEquals(1, path.unauthorized());
                assertTrue(path.sent.isEmpty());
                assertEquals(2, calls.get());

                releaseRenewal.countDown();
                assertTrue(await(() -> transport.cachedAddresses(UPSTREAM_HOST).equals(Optional.of(List.of(replacement)))));
                transport.refreshActiveHosts(Set.of(UPSTREAM_HOST));
                path.assertForwarded(3, replacement);
                transport.preResolveHost("barrier.example");
                assertTrue(await(() -> transport.cachedAddresses("barrier.example").isPresent()));
                assertEquals(2, calls.get());
            } finally {
                releaseRenewal.countDown();
            }
        }
    }

    @Test
    void failedRenewalKeepsTheLastResultOnlyUntilItsOriginalExpiry() throws Exception {
        var clock = new AtomicLong();
        var source = InetAddress.getByName("127.0.0.1");
        var expectedFailure = new UnknownHostException(UPSTREAM_HOST);
        var calls = new AtomicInteger();
        var retryEntered = new CountDownLatch(1);
        var releaseRetry = new CountDownLatch(1);
        try (var transport = controlledTransport(clock, host -> {
                 int attempt = calls.incrementAndGet();
                 if (attempt == 2) throw expectedFailure;
                 if (attempt > 2) {
                     retryEntered.countDown();
                     awaitRelease(releaseRetry);
                 }
                 return new InetAddress[]{source};
             });
             var path = new ActivePath(transport, clock)) {
            try {
                transport.refreshActiveHosts(Set.of(UPSTREAM_HOST));
                assertTrue(await(() -> transport.cachedAddresses(UPSTREAM_HOST).isPresent()));
                clock.set(REFRESH_AT);
                transport.refreshActiveHosts(Set.of(UPSTREAM_HOST));
                assertTrue(await(() -> transport.addressFailure(UPSTREAM_HOST).isPresent()));
                assertSame(expectedFailure, transport.addressFailure(UPSTREAM_HOST).orElseThrow());
                assertTrue(transport.failure().isEmpty());

                clock.set(EXPIRES_AT - 1);
                path.assertForwarded(1, source);
                clock.set(EXPIRES_AT);
                assertFalse(path.receive(path.wire(2), source, UPSTREAM_DATA_PORT));
                assertEquals(1, path.unauthorized());
                assertTrue(path.sent.isEmpty());

                assertTrue(retryEntered.await(1, TimeUnit.SECONDS));
                releaseRetry.countDown();
                assertTrue(await(() -> transport.cachedAddresses(UPSTREAM_HOST).isPresent()
                        && transport.addressFailure(UPSTREAM_HOST).isEmpty()));
                path.assertForwarded(3, source);
                assertEquals(3, calls.get());
            } finally {
                releaseRetry.countDown();
            }
        }
    }

    @Test
    void removedHostIgnoresInflightRenewalEvenWhenReactivatedBeforeItFinishes() throws Exception {
        var clock = new AtomicLong();
        var original = InetAddress.getByName("127.0.0.1");
        var stale = InetAddress.getByName("127.0.0.2");
        var reactivated = InetAddress.getByName("127.0.0.3");
        var calls = new AtomicInteger();
        var renewalEntered = new CountDownLatch(1);
        var releaseRenewal = new CountDownLatch(1);
        var reactivationEntered = new CountDownLatch(1);
        var releaseReactivation = new CountDownLatch(1);
        try (var transport = controlledTransport(clock, host -> {
            int attempt = calls.incrementAndGet();
            if (attempt == 1) return new InetAddress[]{original};
            if (attempt == 2) {
                renewalEntered.countDown();
                awaitRelease(releaseRenewal);
                return new InetAddress[]{stale};
            }
            reactivationEntered.countDown();
            awaitRelease(releaseReactivation);
            return new InetAddress[]{reactivated};
        })) {
            try {
                transport.refreshActiveHosts(Set.of(UPSTREAM_HOST));
                assertTrue(await(() -> transport.cachedAddresses(UPSTREAM_HOST).isPresent()));
                clock.set(REFRESH_AT);
                transport.refreshActiveHosts(Set.of(UPSTREAM_HOST));
                assertTrue(renewalEntered.await(1, TimeUnit.SECONDS));

                transport.refreshActiveHosts(Set.of());
                assertTrue(transport.cachedAddresses(UPSTREAM_HOST).isEmpty());
                transport.refreshActiveHosts(Set.of(UPSTREAM_HOST));
                releaseRenewal.countDown();
                assertTrue(reactivationEntered.await(1, TimeUnit.SECONDS));
                assertTrue(transport.cachedAddresses(UPSTREAM_HOST).isEmpty(),
                        "The retired entry must not publish into its replacement");

                releaseReactivation.countDown();
                assertTrue(await(() -> transport.cachedAddresses(UPSTREAM_HOST)
                        .equals(Optional.of(List.of(reactivated)))));
                assertEquals(3, calls.get());
                assertTrue(transport.failure().isEmpty());
            } finally {
                releaseRenewal.countDown();
                releaseReactivation.countDown();
            }
        }
    }

    private static void awaitRelease(CountDownLatch latch) throws IOException {
        try {
            if (!latch.await(3, TimeUnit.SECONDS)) throw new IOException("Controlled resolution was not released");
        } catch (InterruptedException interrupted) {
            Thread.currentThread().interrupt();
            throw new IOException("Controlled resolution interrupted", interrupted);
        }
    }

    private static UdpTransport controlledTransport(AtomicLong clock, UdpTransport.HostResolver resolver)
            throws Exception {
        return new UdpTransport("127.0.0.1", freeUdpPort(), (bytes, remote) -> { }, Duration.ofSeconds(1),
                resolver, clock::get);
    }

    private static boolean await(BooleanSupplier condition) throws InterruptedException {
        long deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(1);
        while (!condition.getAsBoolean() && System.nanoTime() < deadline) Thread.sleep(5);
        return condition.getAsBoolean();
    }

    private record Send(Neighbor.Session target, byte[] bytes) { }

    private static final class ActivePath implements AutoCloseable {
        private final UUID stream = UUID.randomUUID();
        private final UUID epoch = UUID.randomUUID();
        private final Neighbor.Session child = session("C1", "viewer.example", 5102);
        private final LinkedBlockingQueue<Send> sent = new LinkedBlockingQueue<>();
        private final StreamForwarder forwarder;

        private ActivePath(UdpTransport transport, AtomicLong clock) {
            UUID serverInstance = UUID.randomUUID();
            var endpoint = new ControlMessage.Endpoint("S", serverInstance, UPSTREAM_HOST, 5100,
                    UPSTREAM_DATA_PORT, NodeRole.SERVER);
            var parent = new Neighbor.Session("S", serverInstance, UUID.randomUUID(), endpoint);
            var lease = new Subscription.Lease(0, TimeUnit.SECONDS.toNanos(90));
            var branch = new Subscription(stream, epoch, child, UUID.randomUUID(), 0, UUID.randomUUID(),
                    List.of("S", "R", "C1"), 90_000, Subscription.State.ACTIVE, Optional.of(lease));
            var route = new Route.Confirmation(stream, "S", epoch, false, Optional.of(parent), List.of("S", "R"),
                    Map.of("C1", branch), Set.of(), Optional.of(lease), 0);
            var empty = RoutingService.emptySnapshot();
            var snapshot = new RoutingService.Snapshot(0, empty.catalog(), Map.of(), empty.diagnostics(),
                    Map.of(stream, route), Map.of());
            forwarder = new StreamForwarder(() -> snapshot, (target, bytes) -> sent.offer(new Send(target, bytes)),
                    (id, bytes) -> false, 8, clock::get, transport::cachedAddresses);
        }

        private byte[] wire(long sequence) throws Exception {
            return datagram(stream, epoch, sequence);
        }

        private boolean receive(byte[] bytes, InetAddress source, int port) {
            return forwarder.acceptDatagram(bytes, new InetSocketAddress(source, port));
        }

        private long unauthorized() {
            return forwarder.metricsSnapshot(stream).discarded()
                    .getOrDefault(StreamForwarder.DiscardReason.UNAUTHORIZED_UPSTREAM, 0L);
        }

        private void assertForwarded(long sequence, InetAddress source) throws Exception {
            byte[] bytes = wire(sequence);
            assertTrue(receive(bytes, source, UPSTREAM_DATA_PORT));
            assertSent(bytes);
        }

        private void assertSent(byte[] expected) throws InterruptedException {
            var send = sent.poll(1, TimeUnit.SECONDS);
            assertNotNull(send, "Confirmed child must receive the datagram");
            assertEquals(child, send.target());
            assertArrayEquals(expected, send.bytes());
        }

        @Override
        public void close() {
            forwarder.close();
        }
    }


    private static boolean awaitCalls(AtomicInteger calls, int expected, long timeoutMillis)
            throws InterruptedException {
        long deadline = System.nanoTime() + TimeUnit.MILLISECONDS.toNanos(timeoutMillis);
        while (calls.get() < expected && System.nanoTime() < deadline)
            Thread.sleep(5);
        return calls.get() >= expected;
    }
}
