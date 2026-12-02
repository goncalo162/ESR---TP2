package pt.uminho.esr.ott.integration;

import org.junit.jupiter.api.Test;
import pt.uminho.esr.ott.overlay.NodeRole;
import pt.uminho.esr.ott.overlay.Neighbor;
import pt.uminho.esr.ott.protocol.ControlMessage;
import pt.uminho.esr.ott.routing.Route;
import pt.uminho.esr.ott.routing.RoutingService;
import pt.uminho.esr.ott.routing.Subscription;
import pt.uminho.esr.ott.streaming.StreamForwarder;
import pt.uminho.esr.ott.streaming.StreamPacket;
import pt.uminho.esr.ott.transport.UdpTransport;

import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.nio.ByteBuffer;
import java.nio.channels.DatagramChannel;
import java.time.Duration;
import java.util.LinkedHashMap;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicReference;

import static org.junit.jupiter.api.Assertions.*;

@org.junit.jupiter.api.Timeout(20)
class VideoForwardingIntegrationTest {
    private record DatagramKey(UUID stream, UUID epoch, long frame, int fragment) { }

    private static int freeUdpPort() throws Exception {
        try (var channel = DatagramChannel.open()) {
            channel.bind(new InetSocketAddress("127.0.0.1", 0));
            return ((InetSocketAddress) channel.getLocalAddress()).getPort();
        }
    }

    private static DatagramChannel loopback(int port) throws Exception {
        var channel = DatagramChannel.open();
        channel.bind(new InetSocketAddress("127.0.0.1", port));
        channel.configureBlocking(false);
        return channel;
    }

    private static Neighbor.Session session(String node, String host, int controlPort, int dataPort,
                                             NodeRole role) {
        UUID instance = UUID.randomUUID();
        var endpoint = new ControlMessage.Endpoint(node, instance, host, controlPort, dataPort, role);
        return new Neighbor.Session(node, instance, UUID.randomUUID(), endpoint);
    }

    private static Subscription subscription(UUID stream, UUID epoch, Neighbor.Session child, long now) {
        var lease = new Subscription.Lease(now, 60_000_000_000L);
        return new Subscription(stream, epoch, child, UUID.randomUUID(), 1,
                UUID.randomUUID(), List.of("S0", "R1", child.nodeId()),
                5000, Subscription.State.ACTIVE, Optional.of(lease));
    }

    private static RoutingService.Snapshot snapshot(long now, Map<UUID, Route.Confirmation> forwarding) {
        var empty = RoutingService.emptySnapshot();
        return new RoutingService.Snapshot(now, empty.catalog(), Map.of(), empty.diagnostics(), forwarding);
    }

    private static byte[] datagram(UUID stream, UUID epoch, long frame) throws Exception {
        byte[] payload = new byte[]{(byte) frame};
        return StreamPacket.encode(new StreamPacket(stream, epoch, frame, frame * 1000L,
                1, 0, 1, payload));
    }

    private static DatagramKey key(byte[] wire) throws Exception {
        StreamPacket packet = StreamPacket.decode(wire);
        return new DatagramKey(packet.streamId(), packet.sessionId(), packet.frameSeq(),
                packet.fragmentIndex());
    }

    private static Set<DatagramKey> keys(List<byte[]> datagrams) throws Exception {
        var result = new java.util.HashSet<DatagramKey>();
        for (byte[] datagram : datagrams) result.add(key(datagram));
        return Set.copyOf(result);
    }

    private static List<byte[]> receiveDatagrams(DatagramChannel sink, int maximum,
                                                 long timeoutMillis) throws Exception {
        long deadline = System.nanoTime() + TimeUnit.MILLISECONDS.toNanos(timeoutMillis);
        List<byte[]> received = new ArrayList<>();
        ByteBuffer buffer = ByteBuffer.allocate(StreamPacket.MAX_DATAGRAM_BYTES);
        while (System.nanoTime() < deadline) {
            buffer.clear();
            var source = sink.receive(buffer);
            if (source != null) {
                assertTrue(buffer.position() >= StreamPacket.HEADER_BYTES + 1);
                byte[] copy = new byte[buffer.position()];
                buffer.flip();
                buffer.get(copy);
                received.add(copy);
            } else {
                Thread.sleep(5);
            }
            if (received.size() >= maximum) break;
        }
        return List.copyOf(received);
    }

    @Test
    void sourceRelayTwoSinksLoopbackAndRejectsUnauthorizedAndStaleEpoch() throws Exception {
        final long now = 1_000_000_000L;
        UUID stream = UUID.randomUUID();
        UUID epoch = UUID.randomUUID();

        int relayPort = freeUdpPort();
        int sourcePort = freeUdpPort();
        int sink1Port = freeUdpPort();
        int sink2Port = freeUdpPort();

        var source = session("S0", "127.0.0.1", 31001, sourcePort, NodeRole.SERVER);
        var sink1 = session("C1", "127.0.0.1", 31002, sink1Port, NodeRole.CLIENT);
        var sink2 = session("C2", "127.0.0.1", 31003, sink2Port, NodeRole.CLIENT);
        LinkedHashMap<String, Subscription> children = new LinkedHashMap<>();
        children.put("C1", subscription(stream, epoch, sink1, now));
        children.put("C2", subscription(stream, epoch, sink2, now));
        var confirmation = new Route.Confirmation(stream, "S0", epoch, false,
                Optional.of(source), List.of("S0", "R1"), Map.copyOf(children), Set.of(),
                Optional.of(new Subscription.Lease(now, 60_000_000_000L)), 1);

        var ref = new AtomicReference<UdpTransport>();
        var ingress = new CopyOnWriteArrayList<byte[]>();
        var firstThreeIngress = new CountDownLatch(3);
        var duplicateIngress = new CountDownLatch(1);
        var ingressCount = new AtomicInteger();
        try (var forwarder = new StreamForwarder(
                () -> snapshot(now, Map.of(stream, confirmation)),
                (session, datagram) -> {
                    UdpTransport transport = ref.get();
                    return transport != null && transport.send(session, datagram);
                },
                (id, datagram) -> true,
                64, () -> now, host -> {
                    UdpTransport transport = ref.get();
                    return transport == null ? Optional.empty()
                            : transport.cachedAddresses(host);
                });
             var relay = new UdpTransport("127.0.0.1", relayPort,
                     (wire, remote) -> {
                         forwarder.acceptDatagram(wire, remote);
                         int count = ingressCount.incrementAndGet();
                         if (count <= 4) {
                             ingress.add(wire.clone());
                             if (count <= 3) firstThreeIngress.countDown();
                             if (count == 4) duplicateIngress.countDown();
                         }
                     }, Duration.ofSeconds(2));
             var sourceChannel = loopback(sourcePort);
             var sinkChannel1 = loopback(sink1Port);
             var sinkChannel2 = loopback(sink2Port)) {
            ref.set(relay);
            relay.preResolveHost("127.0.0.1");
            for (int i = 0; i < 100 && relay.cachedAddresses("127.0.0.1").isEmpty(); i++)
                Thread.sleep(10);
            assertTrue(relay.cachedAddresses("127.0.0.1").isPresent());

            byte[][] wires = new byte[3][];
            for (int frame = 1; frame <= 3; frame++) {
                wires[frame - 1] = datagram(stream, epoch, frame);
                sourceChannel.send(ByteBuffer.wrap(wires[frame - 1]),
                        new InetSocketAddress("127.0.0.1", relayPort));
            }

            List<byte[]> c1 = receiveDatagrams(sinkChannel1, 3, 1500);
            List<byte[]> c2 = receiveDatagrams(sinkChannel2, 3, 1500);
            assertTrue(firstThreeIngress.await(1, TimeUnit.SECONDS));
            assertEquals(3, ingress.size(), "Exactly F datagrams must cross the measured trunk");
            assertEquals(3, c1.size());
            assertEquals(3, c2.size());
            Set<DatagramKey> expected = keys(List.of(wires));
            assertEquals(expected, keys(ingress));
            assertEquals(expected, keys(c1));
            assertEquals(expected, keys(c2));
            for (byte[] wire : wires) {
                assertTrue(c1.stream().anyMatch(copy -> java.util.Arrays.equals(wire, copy)));
                assertTrue(c2.stream().anyMatch(copy -> java.util.Arrays.equals(wire, copy)));
            }

            sourceChannel.send(ByteBuffer.wrap(wires[0]),
                    new InetSocketAddress("127.0.0.1", relayPort));
            assertTrue(duplicateIngress.await(1, TimeUnit.SECONDS));
            assertEquals(4, ingress.size());
            assertEquals(expected, keys(ingress), "Duplicate keys must not be forwarded");
            assertTrue(receiveDatagrams(sinkChannel1, 1, 150).isEmpty());
            assertTrue(receiveDatagrams(sinkChannel2, 1, 150).isEmpty());

            byte[] staleEpoch = datagram(stream, UUID.randomUUID(), 21);
            sourceChannel.send(ByteBuffer.wrap(staleEpoch),
                    new InetSocketAddress("127.0.0.1", relayPort));
            try (var unauthorized = loopback(freeUdpPort())) {
                unauthorized.send(ByteBuffer.wrap(datagram(stream, epoch, 20)),
                        new InetSocketAddress("127.0.0.1", relayPort));
            }
            long rejectionDeadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(1);
            while (System.nanoTime() < rejectionDeadline) {
                var discarded = forwarder.metricsSnapshot(stream).discarded();
                if (discarded.getOrDefault(StreamForwarder.DiscardReason.STALE_EPOCH, 0L) == 1
                        && discarded.getOrDefault(
                                StreamForwarder.DiscardReason.UNAUTHORIZED_UPSTREAM, 0L) == 1)
                    break;
                Thread.sleep(5);
            }
            assertTrue(receiveDatagrams(sinkChannel1, 1, 150).isEmpty());
            assertTrue(receiveDatagrams(sinkChannel2, 1, 150).isEmpty());

            var metrics = forwarder.metricsSnapshot(stream);
            assertEquals(3, metrics.accepted());
            assertEquals(6, metrics.sent());
            assertEquals(0, metrics.localDelivered());
            assertEquals(1,
                    metrics.discarded().getOrDefault(StreamForwarder.DiscardReason.DUPLICATE, 0L));
            assertEquals(1,
                    metrics.discarded().getOrDefault(
                            StreamForwarder.DiscardReason.UNAUTHORIZED_UPSTREAM, 0L));
            assertEquals(1,
                    metrics.discarded().getOrDefault(StreamForwarder.DiscardReason.STALE_EPOCH, 0L));

            forwarder.requestShutdown();
            assertTrue(forwarder.awaitTermination(Duration.ofSeconds(1)));
            relay.requestShutdown();
            assertTrue(relay.awaitTermination(Duration.ofSeconds(1)));
            assertTrue(forwarder.failure().isEmpty());
            assertTrue(relay.failure().isEmpty());
            sourceChannel.close();
            sinkChannel1.close();
            sinkChannel2.close();
            assertFalse(sourceChannel.isOpen());
            assertFalse(sinkChannel1.isOpen());
            assertFalse(sinkChannel2.isOpen());
        }
    }
}
