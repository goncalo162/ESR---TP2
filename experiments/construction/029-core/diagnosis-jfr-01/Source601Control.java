import java.net.DatagramPacket;
import java.net.DatagramSocket;
import java.net.InetAddress;
import java.net.SocketTimeoutException;
import java.time.Duration;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import java.util.function.BooleanSupplier;

import pt.uminho.esr.ott.overlay.Neighbor;
import pt.uminho.esr.ott.overlay.NodeRole;
import pt.uminho.esr.ott.protocol.ControlMessage;
import pt.uminho.esr.ott.routing.Route;
import pt.uminho.esr.ott.routing.RoutingService;
import pt.uminho.esr.ott.routing.Subscription;
import pt.uminho.esr.ott.server.StreamingServer;
import pt.uminho.esr.ott.streaming.StreamForwarder;
import pt.uminho.esr.ott.streaming.StreamPacket;
import pt.uminho.esr.ott.transport.UdpTransport;

/** An isolated public-API control of tracing, forwarder admission and UDP expiry. */
class Source601Control {
    private static final UUID STREAM = UUID.fromString("00000000-0000-4000-8000-000000000001");
    private static final UUID EPOCH = UUID.fromString("10000000-0000-4000-8000-000000000001");
    private static final UUID CONNECTION = UUID.fromString("20000000-0000-4000-8000-000000000001");
    private static final Duration BUDGET = Duration.ofSeconds(3);

    public static void main(String[] args) throws Exception {
        boolean expiry = args[0].equals("expiry");
        InetAddress loopback = InetAddress.getByName("127.0.0.1");
        String host = loopback.getHostAddress();
        try (DatagramSocket receiver = new DatagramSocket(0, loopback)) {
            receiver.setSoTimeout(350);
            System.setProperty("ott.diagnostic.source601.peerHost", host);
            System.setProperty("ott.diagnostic.source601.peerPort", Integer.toString(receiver.getLocalPort()));
            int sendPort;
            try (DatagramSocket reservation = new DatagramSocket(0, loopback)) {
                sendPort = reservation.getLocalPort();
            }
            var child = new Neighbor.Session("R", EPOCH, CONNECTION,
                    new ControlMessage.Endpoint("R", EPOCH, host, 5002, receiver.getLocalPort(), NodeRole.RELAY));
            var lease = new Subscription.Lease(System.nanoTime(), Duration.ofSeconds(90).toNanos());
            var subscription = new Subscription(STREAM, EPOCH, child, UUID.randomUUID(), 0, UUID.randomUUID(),
                    List.of("S", "R"), 90_000, Subscription.State.ACTIVE, Optional.of(lease));
            var confirmation = new Route.Confirmation(STREAM, "S", EPOCH, true, Optional.empty(),
                    List.of("S"), Map.of("R", subscription), Set.of(), Optional.empty(), 0);
            var empty = RoutingService.emptySnapshot();
            var snapshot = new RoutingService.Snapshot(System.nanoTime(), empty.catalog(), Map.of(),
                    empty.diagnostics(), Map.of(STREAM, confirmation), Map.of());
            try (var sender = new UdpTransport(host, sendPort, (bytes, remote) -> {}, BUDGET);
                 var forwarder = new StreamForwarder(() -> snapshot, sender::send, (stream, bytes) -> false,
                         4, System::nanoTime, sender::cachedAddresses)) {
                sender.refreshActiveHosts(Set.of(host));
                await(() -> sender.cachedAddresses(host).isPresent(), BUDGET);
                require(forwarder.injectLocalFrame(emission(600, confirmation)), "600 local admission");
                receive(receiver, 600);
                System.out.println("CONTROL sequence=600 admitted=true receivedFragments=2");

                if (expiry) {
                    await(() -> sender.cachedAddresses(host).isEmpty(), Duration.ofSeconds(63));
                    require(forwarder.injectLocalFrame(emission(601, confirmation)), "601 local admission");
                    await(() -> forwarder.metricsSnapshot(STREAM).discarded()
                            .getOrDefault(StreamForwarder.DiscardReason.SEND_FAILED, 0L) == 2, BUDGET);
                    try {
                        receiver.receive(new DatagramPacket(new byte[1200], 1200));
                        throw new AssertionError("601 reached the socket over the expired cache");
                    } catch (SocketTimeoutException expected) {
                        System.out.println("CONTROL sequence=601 admitted=true sendFailedFragments=2 receivedFragments=0");
                    }
                    sender.refreshActiveHosts(Set.of(host));
                    await(() -> sender.cachedAddresses(host).isPresent(), BUDGET);
                }

                require(forwarder.injectLocalFrame(emission(602, confirmation)), "602 local admission");
                receive(receiver, 602);
                System.out.println("CONTROL sequence=602 admitted=true receivedFragments=2");
                require(forwarder.injectLocalFrame(emission(605, confirmation)), "605 local admission");
                receive(receiver, 605);
                System.out.println("CONTROL sequence=605 receivedFragments=2 outsideTraceRange=true");

                forwarder.requestShutdown();
                require(!forwarder.injectLocalFrame(emission(603, confirmation)), "603 should be refused locally");
                require(forwarder.awaitTermination(BUDGET), "forwarder cleanup");
                sender.requestShutdown();
                require(sender.awaitTermination(BUDGET), "transport cleanup");
                System.out.println("CONTROL sequence=603 admitted=false cleanup=true");
            }
        }
        System.out.println("JDK21_CONTROL_PASS expiry=" + expiry);
    }

    private static StreamingServer.FrameEmission emission(long sequence, Route.Confirmation confirmation) {
        byte[] frame = new byte[1200];
        return new StreamingServer.FrameEmission(STREAM, EPOCH, sequence, sequence * 100_000_000L,
                frame.length, frame, confirmation);
    }

    private static void receive(DatagramSocket socket, long sequence) throws Exception {
        var indices = new java.util.HashSet<Integer>();
        for (int i = 0; i < 2; i++) {
            byte[] data = new byte[StreamPacket.MAX_DATAGRAM_BYTES];
            var packet = new DatagramPacket(data, data.length);
            socket.receive(packet);
            var frame = StreamPacket.decode(data, 0, packet.getLength());
            require(frame.streamId().equals(STREAM) && frame.sessionId().equals(EPOCH)
                    && frame.frameSeq() == sequence && frame.fragmentCount() == 2, "wrong datagram identity");
            indices.add(frame.fragmentIndex());
        }
        require(indices.equals(Set.of(0, 1)), "incomplete frame");
    }

    private static void await(BooleanSupplier predicate, Duration budget) throws InterruptedException {
        long end = System.nanoTime() + budget.toNanos();
        while (!predicate.getAsBoolean()) {
            require(System.nanoTime() < end, "control deadline");
            Thread.sleep(5);
        }
    }

    private static void require(boolean passed, String condition) {
        if (!passed) throw new AssertionError(condition);
    }
}
