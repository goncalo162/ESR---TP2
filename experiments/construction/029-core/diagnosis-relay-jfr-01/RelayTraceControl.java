import java.net.DatagramPacket;
import java.net.DatagramSocket;
import java.net.InetAddress;
import java.net.SocketTimeoutException;
import java.time.Duration;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;
import java.util.function.BooleanSupplier;

import pt.uminho.esr.ott.overlay.Neighbor;
import pt.uminho.esr.ott.overlay.NodeRole;
import pt.uminho.esr.ott.protocol.ControlMessage;
import pt.uminho.esr.ott.routing.Route;
import pt.uminho.esr.ott.routing.RoutingService;
import pt.uminho.esr.ott.routing.Subscription;
import pt.uminho.esr.ott.streaming.StreamForwarder;
import pt.uminho.esr.ott.streaming.StreamPacket;
import pt.uminho.esr.ott.transport.UdpTransport;

/** Real UDP loopback with an explicit, controlled forwarding view. */
class RelayTraceControl {
    private static final UUID STREAM = UUID.fromString("00000000-0000-4000-8000-000000000001");
    private static final UUID EPOCH = UUID.fromString("10000000-0000-4000-8000-000000000001");
    private static final Duration BUDGET = Duration.ofSeconds(3);

    public static void main(String[] args) throws Exception {
        boolean expiry = args[0].equals("expiry");
        InetAddress relayAddress = InetAddress.getByName("127.0.0.2");
        try (DatagramSocket source = socket("127.0.0.1");
             DatagramSocket c1 = socket("127.0.0.3");
             DatagramSocket c2 = socket("127.0.0.4")) {
            int relayPort;
            try (DatagramSocket reservation = socket(relayAddress.getHostAddress())) {
                relayPort = reservation.getLocalPort();
            }
            var parent = session("S", source, NodeRole.SERVER);
            var first = session("C1", c1, NodeRole.CLIENT);
            var second = session("C2", c2, NodeRole.CLIENT);
            var lease = new Subscription.Lease(System.nanoTime(), Duration.ofSeconds(90).toNanos());
            var view = new Route.Confirmation(STREAM, "S", EPOCH, false, Optional.of(parent), List.of("S", "R"),
                    Map.of("C1", branch(first, lease), "C2", branch(second, lease)), Set.of(), Optional.of(lease), 0);
            var empty = RoutingService.emptySnapshot();
            var snapshot = new RoutingService.Snapshot(System.nanoTime(), empty.catalog(), Map.of(),
                    empty.diagnostics(), Map.of(STREAM, view), Map.of());
            var reference = new AtomicReference<StreamForwarder>();
            try (var transport = new UdpTransport(relayAddress.getHostAddress(), relayPort,
                         (data, address) -> reference.get().acceptDatagram(data, address), BUDGET);
                 var relay = new StreamForwarder(() -> snapshot, transport::send, (stream, data) -> false,
                         8, System::nanoTime, transport::cachedAddresses)) {
                reference.set(relay);
                String s = parent.endpoint().host();
                String h1 = first.endpoint().host();
                String h2 = second.endpoint().host();
                transport.refreshActiveHosts(Set.of(s, h1, h2));
                await(() -> Set.of(s, h1, h2).stream().allMatch(h -> transport.cachedAddresses(h).isPresent()), BUDGET);

                send(source, relayAddress, relayPort, 10);
                receive(c1, 10);
                receive(c2, 10);
                System.out.println("CONTROL sequence=10 ingress=true C1=2 C2=2");

                transport.refreshActiveHosts(Set.of(s, h1));
                send(source, relayAddress, relayPort, 11);
                receive(c1, 11);
                expectSilence(c2);
                require(discarded(relay, StreamForwarder.DiscardReason.SEND_FAILED) == 2, "C2 send refusals");
                System.out.println("CONTROL sequence=11 C1=2 C2=0 egressRefusals=2");

                if (expiry) {
                    await(() -> transport.cachedAddresses(s).isEmpty(), Duration.ofSeconds(63));
                    send(source, relayAddress, relayPort, 12);
                    await(() -> discarded(relay, StreamForwarder.DiscardReason.UNAUTHORIZED_UPSTREAM) == 2, BUDGET);
                    expectSilence(c1);
                    expectSilence(c2);
                    System.out.println("CONTROL sequence=12 C1=0 C2=0 ingressRefusals=2");
                    transport.refreshActiveHosts(Set.of(s, h1, h2));
                    await(() -> Set.of(s, h1, h2).stream().allMatch(h -> transport.cachedAddresses(h).isPresent()), BUDGET);
                    send(source, relayAddress, relayPort, 13);
                    receive(c1, 13);
                    receive(c2, 13);
                    System.out.println("CONTROL sequence=13 ingress=true C1=2 C2=2");
                }

                relay.requestShutdown();
                transport.requestShutdown();
                require(relay.awaitTermination(BUDGET) && transport.awaitTermination(BUDGET), "physical cleanup");
            }
        }
        System.out.println("RELAY_CONTROL_PASS expiry=" + expiry);
    }

    private static DatagramSocket socket(String address) throws Exception {
        DatagramSocket socket = new DatagramSocket(0, InetAddress.getByName(address));
        socket.setSoTimeout(200);
        return socket;
    }

    private static Neighbor.Session session(String node, DatagramSocket socket, NodeRole role) {
        UUID instance = UUID.randomUUID();
        return new Neighbor.Session(node, instance, UUID.randomUUID(),
                new ControlMessage.Endpoint(node, instance, socket.getLocalAddress().getHostAddress(),
                        5100, socket.getLocalPort(), role));
    }

    private static Subscription branch(Neighbor.Session child, Subscription.Lease lease) {
        return new Subscription(STREAM, EPOCH, child, UUID.randomUUID(), 0, UUID.randomUUID(),
                List.of("S", "R", child.nodeId()), 90_000, Subscription.State.ACTIVE, Optional.of(lease));
    }

    private static long discarded(StreamForwarder relay, StreamForwarder.DiscardReason reason) {
        return relay.metricsSnapshot(STREAM).discarded().getOrDefault(reason, 0L);
    }

    private static void send(DatagramSocket source, InetAddress peer, int port, long sequence) throws Exception {
        for (StreamPacket packet : StreamPacket.fragment(STREAM, EPOCH, sequence, sequence * 100_000, new byte[1200])) {
            byte[] data = StreamPacket.encode(packet);
            source.send(new DatagramPacket(data, data.length, peer, port));
        }
    }

    private static void receive(DatagramSocket socket, long sequence) throws Exception {
        Set<Integer> indices = new HashSet<>();
        for (int i = 0; i < 2; i++) {
            byte[] buffer = new byte[1200];
            var packet = new DatagramPacket(buffer, buffer.length);
            socket.receive(packet);
            StreamPacket decoded = StreamPacket.decode(buffer, 0, packet.getLength());
            require(decoded.streamId().equals(STREAM) && decoded.sessionId().equals(EPOCH)
                    && decoded.frameSeq() == sequence && decoded.fragmentCount() == 2, "datagram identity");
            indices.add(decoded.fragmentIndex());
        }
        require(indices.equals(Set.of(0, 1)), "complete fragments");
    }

    private static void expectSilence(DatagramSocket socket) throws Exception {
        try {
            socket.receive(new DatagramPacket(new byte[1200], 1200));
            throw new AssertionError("unexpected datagram");
        } catch (SocketTimeoutException expected) {
            // Expected for this controlled negative.
        }
    }

    private static void await(BooleanSupplier predicate, Duration budget) throws InterruptedException {
        long end = System.nanoTime() + budget.toNanos();
        while (!predicate.getAsBoolean()) {
            require(System.nanoTime() < end, "control deadline");
            Thread.sleep(5);
        }
    }

    private static void require(boolean passed, String label) {
        if (!passed) throw new AssertionError(label);
    }
}
