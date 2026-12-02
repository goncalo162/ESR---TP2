package pt.uminho.esr.ott.streaming;

import org.junit.jupiter.api.Test;
import pt.uminho.esr.ott.protocol.MessageType;
import pt.uminho.esr.ott.overlay.NodeRole;
import pt.uminho.esr.ott.overlay.Neighbor;
import pt.uminho.esr.ott.protocol.ControlMessage;
import pt.uminho.esr.ott.protocol.ProtocolException;
import pt.uminho.esr.ott.routing.Route;
import pt.uminho.esr.ott.routing.RoutingService;
import pt.uminho.esr.ott.routing.Subscription;
import pt.uminho.esr.ott.transport.Connection;
import pt.uminho.esr.ott.transport.Transport;

import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.SocketAddress;
import java.time.Duration;
import java.util.Arrays;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.ConcurrentLinkedQueue;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.LinkedBlockingQueue;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicLong;
import java.util.concurrent.atomic.AtomicReference;

import static org.junit.jupiter.api.Assertions.*;

@org.junit.jupiter.api.Timeout(15)
class StreamForwarderTest {
    private static final long NOW = 1_000_000_000L;
    private static final long LEASE = 60_000_000_000L;

    private static Neighbor.Session session(String node, String host, int dataPort, NodeRole role) {
        UUID instance = UUID.randomUUID();
        var endpoint = new ControlMessage.Endpoint(node, instance, host, 19000 + dataPort % 100,
                dataPort, role);
        return new Neighbor.Session(node, instance, UUID.randomUUID(), endpoint);
    }

    private static Subscription subscription(UUID stream, UUID epoch, Neighbor.Session child) {
        var lease = new Subscription.Lease(NOW, LEASE);
        return new Subscription(stream, epoch, child, UUID.randomUUID(), 1,
                UUID.randomUUID(), List.of("S0", "R1", child.nodeId()),
                5000, Subscription.State.ACTIVE, Optional.of(lease));
    }

    private static Route.Confirmation relayConfirmation(UUID stream, UUID epoch,
            Neighbor.Session upstream, Neighbor.Session... children) {
        java.util.LinkedHashMap<String, Subscription> map = new java.util.LinkedHashMap<>();
        for (Neighbor.Session child : children)
            map.put(child.nodeId(), subscription(stream, epoch, child));
        return new Route.Confirmation(stream, "S0", epoch, false, Optional.of(upstream),
                List.of("S0", "R1"), Map.copyOf(map), Set.of(),
                Optional.of(new Subscription.Lease(NOW, LEASE)), 1);
    }

    private static RoutingService.Snapshot snapshot(Map<UUID, Route.Confirmation> forwarding) {
        var empty = RoutingService.emptySnapshot();
        return new RoutingService.Snapshot(empty.capturedAtNanos(), empty.catalog(),
                Map.of(), empty.diagnostics(), forwarding);
    }

    private static StreamPacket packet(UUID stream, UUID epoch, long frame, byte[] payload)
            throws ProtocolException {
        byte[] one = payload.length == 1 ? payload : Arrays.copyOf(payload, 1);
        return new StreamPacket(stream, epoch, frame, frame * 1000L,
                1, 0, 1, one);
    }

    private static byte[] datagram(UUID stream, UUID epoch, long frame) throws ProtocolException {
        return StreamPacket.encode(packet(stream, epoch, frame, new byte[]{(byte) frame}));
    }

    private static ControlMessage ping(long sequence) {
        return new ControlMessage(MessageType.PROBE_PING, new UUID(0, sequence), "N",
                new UUID(1, 2), new ControlMessage.Probe(sequence));
    }

    @Test
    void constructorRejectsInvalidEgressCapacity() {
        var empty = RoutingService.emptySnapshot();
        assertThrows(IllegalArgumentException.class,
                () -> new StreamForwarder(() -> empty, (s, d) -> true, (s, d) -> true, 0));
        assertThrows(IllegalArgumentException.class,
                () -> new StreamForwarder(() -> empty, (s, d) -> true, (s, d) -> true, 257));
    }

    @Test
    void unauthorizedUpstreamStaleEpochAndDuplicateProduceNoFanout() throws Exception {
        UUID stream = UUID.randomUUID();
        UUID epoch = UUID.randomUUID();
        var source = session("S0", "127.0.0.1", 30101, NodeRole.SERVER);
        var child = session("C1", "127.0.0.1", 30102, NodeRole.CLIENT);
        var confirmation = relayConfirmation(stream, epoch, source, child);
        var senderCount = new AtomicLong();
        var localCount = new AtomicLong();
        try (var forwarder = new StreamForwarder(() -> snapshot(Map.of(stream, confirmation)),
                (session, datagram) -> { senderCount.incrementAndGet(); return true; },
                (id, datagram) -> { localCount.incrementAndGet(); return true; },
                8, () -> NOW, host -> Optional.of(List.of(java.net.InetAddress.getLoopbackAddress())))) {
            byte[] wire = datagram(stream, epoch, 1);
            SocketAddress authorized = new InetSocketAddress("127.0.0.1", 30101);
            assertTrue(forwarder.acceptDatagram(wire, authorized));
            assertFalse(forwarder.acceptDatagram(wire, authorized));
            assertFalse(forwarder.acceptDatagram(datagram(stream, UUID.randomUUID(), 2),
                    authorized));
            assertFalse(forwarder.acceptDatagram(wire,
                    new InetSocketAddress("127.0.0.1", 39999)));
            for (int i = 0; i < 50 && (senderCount.get() < 1 || forwarder.metricsSnapshot(stream).sent() < 1); i++) Thread.sleep(10);
            var metrics = forwarder.metricsSnapshot(stream);
            assertEquals(1, metrics.accepted());
            assertEquals(1, metrics.sent());
            assertTrue(metrics.discarded().getOrDefault(StreamForwarder.DiscardReason.DUPLICATE, 0L) >= 1);
            assertTrue(metrics.discarded().getOrDefault(StreamForwarder.DiscardReason.UNAUTHORIZED_UPSTREAM, 0L) >= 1);
            assertTrue(metrics.discarded().getOrDefault(StreamForwarder.DiscardReason.STALE_EPOCH, 0L) >= 1);
            assertEquals(0, localCount.get());
        }
    }

    @Test
    void fanoutIsUniqueAndPreservesOtt1Bytes() throws Exception {
        UUID stream = UUID.randomUUID();
        UUID epoch = UUID.randomUUID();
        var source = session("S0", "127.0.0.1", 30201, NodeRole.SERVER);
        var c1 = session("C1", "127.0.0.1", 30202, NodeRole.CLIENT);
        var c2 = session("C2", "127.0.0.1", 30203, NodeRole.CLIENT);
        var confirmation = relayConfirmation(stream, epoch, source, c1, c2);
        var sent = new ConcurrentLinkedQueue<byte[]>();
        var targets = new ConcurrentLinkedQueue<String>();
        try (var forwarder = new StreamForwarder(() -> snapshot(Map.of(stream, confirmation)),
                (session, datagram) -> {
                    targets.add(session.nodeId());
                    sent.add(datagram.clone());
                    return true;
                },
                (id, datagram) -> true,
                8, () -> NOW, host ->
                        Optional.of(List.of(java.net.InetAddress.getLoopbackAddress())))) {
            byte[] wire = datagram(stream, epoch, 7);
            assertTrue(forwarder.acceptDatagram(wire,
                    new InetSocketAddress("127.0.0.1", 30201)));
            for (int i = 0; i < 100 && sent.size() < 2; i++) Thread.sleep(10);
            assertEquals(Set.of("C1", "C2"), Set.copyOf(targets));
            assertEquals(2, sent.size());
            for (byte[] copy : sent) assertArrayEquals(wire, copy);
            assertEquals(2, forwarder.metricsSnapshot(stream).sent());
        }
    }

    @Test
    void crossStreamSharedFifoDropsOldestAndAttributesLossToRemovedStream() throws Exception {
        UUID a = UUID.randomUUID();
        UUID b = UUID.randomUUID();
        UUID ea = UUID.randomUUID();
        UUID eb = UUID.randomUUID();
        var source = session("S0", "127.0.0.1", 30301, NodeRole.SERVER);
        var child = session("C1", "127.0.0.1", 30302, NodeRole.CLIENT);
        var ca = relayConfirmation(a, ea, source, child);
        var cb = relayConfirmation(b, eb, source, child);

        CountDownLatch senderEntered = new CountDownLatch(1);
        CountDownLatch release = new CountDownLatch(1);
        var sentFrames = new ConcurrentLinkedQueue<String>();
        try (var forwarder = new StreamForwarder(() -> snapshot(Map.of(a, ca, b, cb)),
                (session, datagram) -> {
                    StreamPacket packet;
                    try {
                        packet = StreamPacket.decode(datagram);
                    } catch (ProtocolException malformed) {
                        throw new AssertionError(malformed);
                    }
                    sentFrames.add(packet.streamId() + ":" + packet.frameSeq());
                    senderEntered.countDown();
                    try {
                        return release.await(2, TimeUnit.SECONDS);
                    } catch (InterruptedException interrupted) {
                        Thread.currentThread().interrupt();
                        return false;
                    }
                },
                (id, datagram) -> true,
                2, () -> NOW, host ->
                        Optional.of(List.of(java.net.InetAddress.getLoopbackAddress())))) {
            var remote = new InetSocketAddress("127.0.0.1", 30301);
            assertTrue(forwarder.acceptDatagram(datagram(a, ea, 1), remote));
            assertTrue(senderEntered.await(1, TimeUnit.SECONDS));
            assertTrue(forwarder.acceptDatagram(datagram(b, eb, 1), remote));
            assertTrue(forwarder.acceptDatagram(datagram(a, ea, 2), remote));
            assertTrue(forwarder.acceptDatagram(datagram(b, eb, 2), remote));
            for (int i = 0; i < 50; i++) {
                if (forwarder.metricsSnapshot(b).discarded()
                        .getOrDefault(StreamForwarder.DiscardReason.QUEUE_FULL, 0L) >= 1
                        || forwarder.metricsSnapshot(a).discarded()
                        .getOrDefault(StreamForwarder.DiscardReason.QUEUE_FULL, 0L) >= 1)
                    break;
                Thread.sleep(10);
            }
            release.countDown();
            long sendDeadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(1);
            while (sentFrames.size() < 3 && System.nanoTime() < sendDeadline)
                Thread.sleep(10);
            var da = forwarder.metricsSnapshot(a).discarded().getOrDefault(
                    StreamForwarder.DiscardReason.QUEUE_FULL, 0L);
            var db = forwarder.metricsSnapshot(b).discarded().getOrDefault(
                    StreamForwarder.DiscardReason.QUEUE_FULL, 0L);
            assertEquals(List.of(a + ":1", a + ":2", b + ":2"), List.copyOf(sentFrames));
            assertEquals(0, da);
            assertEquals(1, db);
        }
    }

    @Test
    void saturatedSessionDoesNotBlockAnotherOutputOrTcpControlResponse() throws Exception {
        UUID a = UUID.randomUUID();
        UUID b = UUID.randomUUID();
        UUID c = UUID.randomUUID();
        UUID ea = UUID.randomUUID();
        UUID eb = UUID.randomUUID();
        UUID ec = UUID.randomUUID();
        var source = session("S0", "127.0.0.1", 30311, NodeRole.SERVER);
        var slow = session("C1", "127.0.0.1", 30312, NodeRole.CLIENT);
        var fast = session("C2", "127.0.0.1", 30313, NodeRole.CLIENT);
        var ca = relayConfirmation(a, ea, source, slow);
        var cb = relayConfirmation(b, eb, source, slow);
        var cc = relayConfirmation(c, ec, source, fast);
        var response = new LinkedBlockingQueue<ControlMessage>();
        var fastSent = new CountDownLatch(1);
        var slowEntered = new CountDownLatch(1);
        var releaseSlow = new CountDownLatch(1);
        var slowFrames = new ConcurrentLinkedQueue<String>();
        Transport.Listener responder = new Transport.Listener() {
            @Override public void connectionOpen(Connection connection) { }
            @Override public void message(Connection connection, ControlMessage message) {
                if (message.type() == MessageType.PROBE_PING)
                    connection.send(new ControlMessage(MessageType.PROBE_PONG,
                            message.requestId(), "R", new UUID(3, 4), message.payload()));
            }
            @Override public void connectionClosed(Connection connection, Connection.CloseReason reason) { }
        };
        Transport.Listener observer = new Transport.Listener() {
            @Override public void connectionOpen(Connection connection) { }
            @Override public void message(Connection connection, ControlMessage message) {
                response.offer(message);
            }
            @Override public void connectionClosed(Connection connection, Connection.CloseReason reason) { }
        };
        var controlOptions = new Transport.Options(8, 4, Duration.ofSeconds(1), Duration.ofSeconds(1));
        try (var controlServer = new Transport(
                     new InetSocketAddress(InetAddress.getLoopbackAddress(), 0), responder, controlOptions);
             var controlClient = new Transport(
                     new InetSocketAddress(InetAddress.getLoopbackAddress(), 0), observer, controlOptions);
             var forwarder = new StreamForwarder(
                     () -> snapshot(Map.of(a, ca, b, cb, c, cc)),
                     (session, datagram) -> {
                         try {
                             StreamPacket decoded = StreamPacket.decode(datagram);
                             if (session.equals(slow)) {
                                 slowFrames.add(decoded.streamId() + ":" + decoded.frameSeq());
                                 if (decoded.streamId().equals(a) && decoded.frameSeq() == 1) {
                                     slowEntered.countDown();
                                     return releaseSlow.await(2, TimeUnit.SECONDS);
                                 }
                             } else {
                                 fastSent.countDown();
                             }
                             return true;
                         } catch (ProtocolException malformed) {
                             throw new AssertionError(malformed);
                         } catch (InterruptedException interrupted) {
                             Thread.currentThread().interrupt();
                             return false;
                         }
                     },
                     (id, datagram) -> true,
                     2, () -> NOW,
                     host -> Optional.of(List.of(InetAddress.getLoopbackAddress())))) {
            var remote = new InetSocketAddress("127.0.0.1", 30311);
            assertTrue(forwarder.acceptDatagram(datagram(a, ea, 1), remote));
            assertTrue(slowEntered.await(1, TimeUnit.SECONDS));
            assertTrue(forwarder.acceptDatagram(datagram(b, eb, 1), remote));
            assertTrue(forwarder.acceptDatagram(datagram(a, ea, 2), remote));
            assertTrue(forwarder.acceptDatagram(datagram(b, eb, 2), remote));
            assertEquals(1, forwarder.metricsSnapshot(b).discarded()
                    .getOrDefault(StreamForwarder.DiscardReason.QUEUE_FULL, 0L));

            assertTrue(forwarder.acceptDatagram(datagram(c, ec, 1), remote));
            assertTrue(fastSent.await(1, TimeUnit.SECONDS),
                    "The uncongested downstream must progress while C1 is blocked");

            Connection control = controlClient.connect(controlServer.localAddress())
                    .get(1, TimeUnit.SECONDS);
            long sentAt = System.nanoTime();
            assertEquals(Connection.SendResult.ACCEPTED, control.send(ping(901)));
            ControlMessage pong = response.poll(1, TimeUnit.SECONDS);
            assertNotNull(pong, "TCP control response missed its timeout during UDP saturation");
            assertEquals(MessageType.PROBE_PONG, pong.type());
            assertEquals(901L, ((ControlMessage.Probe) pong.payload()).probeId());
            assertTrue(System.nanoTime() - sentAt <= TimeUnit.SECONDS.toNanos(1));

            releaseSlow.countDown();
            long deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(1);
            while (slowFrames.size() < 3 && System.nanoTime() < deadline)
                Thread.sleep(5);
            assertEquals(List.of(a + ":1", a + ":2", b + ":2"), List.copyOf(slowFrames));
            assertEquals(0, forwarder.metricsSnapshot(a).discarded()
                    .getOrDefault(StreamForwarder.DiscardReason.QUEUE_FULL, 0L));
            assertEquals(1, forwarder.metricsSnapshot(b).discarded()
                    .getOrDefault(StreamForwarder.DiscardReason.QUEUE_FULL, 0L));

            forwarder.requestShutdown();
            assertTrue(forwarder.awaitTermination(Duration.ofSeconds(1)));
            controlClient.requestClose();
            assertTrue(controlClient.awaitTermination(Duration.ofSeconds(1)));
            controlServer.requestClose();
            assertTrue(controlServer.awaitTermination(Duration.ofSeconds(1)));
        } finally {
            releaseSlow.countDown();
        }
    }

    @Test
    void shutdownTerminatesForwarderWorkers() throws Exception {
        UUID stream = UUID.randomUUID();
        UUID epoch = UUID.randomUUID();
        var source = session("S0", "127.0.0.1", 30401, NodeRole.SERVER);
        var child = session("C1", "127.0.0.1", 30402, NodeRole.CLIENT);
        var confirmation = relayConfirmation(stream, epoch, source, child);
        var forwarder = new StreamForwarder(() -> snapshot(Map.of(stream, confirmation)),
                (session, datagram) -> true, (id, datagram) -> true, 2);
        forwarder.requestShutdown();
        assertTrue(forwarder.awaitTermination(Duration.ofSeconds(1)));
        forwarder.close();
    }
}