package pt.uminho.esr.ott.transport;

import org.junit.jupiter.api.Test;
import pt.uminho.esr.ott.overlay.NodeRole;
import pt.uminho.esr.ott.overlay.Neighbor;
import pt.uminho.esr.ott.protocol.ControlMessage;
import pt.uminho.esr.ott.streaming.StreamPacket;

import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.UnknownHostException;
import java.nio.channels.DatagramChannel;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicReference;

import static org.junit.jupiter.api.Assertions.*;

@org.junit.jupiter.api.Timeout(15)
class UdpTransportTest {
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

    private static boolean awaitCalls(AtomicInteger calls, int expected, long timeoutMillis)
            throws InterruptedException {
        long deadline = System.nanoTime() + TimeUnit.MILLISECONDS.toNanos(timeoutMillis);
        while (calls.get() < expected && System.nanoTime() < deadline)
            Thread.sleep(5);
        return calls.get() >= expected;
    }
}
