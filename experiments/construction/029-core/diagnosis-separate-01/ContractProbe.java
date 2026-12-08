import java.net.DatagramPacket;
import java.net.DatagramSocket;
import java.net.InetAddress;
import java.net.SocketTimeoutException;
import java.time.Duration;
import java.util.Map;
import java.util.Optional;
import java.util.OptionalLong;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.BooleanSupplier;

import pt.uminho.esr.ott.client.StreamingClient;
import pt.uminho.esr.ott.client.VideoPlayer;
import pt.uminho.esr.ott.overlay.Neighbor;
import pt.uminho.esr.ott.overlay.NodeRole;
import pt.uminho.esr.ott.protocol.ControlMessage;
import pt.uminho.esr.ott.routing.RouteMetric;
import pt.uminho.esr.ott.routing.RouteState;
import pt.uminho.esr.ott.routing.RoutingTable;
import pt.uminho.esr.ott.streaming.StreamCatalog;
import pt.uminho.esr.ott.streaming.StreamInfo;
import pt.uminho.esr.ott.streaming.StreamPacket;
import pt.uminho.esr.ott.transport.UdpTransport;

/** Standalone public-API probes against the fixed JAR. No CORE credit. */
class ContractProbe {
    private static final UUID STREAM = UUID.fromString("00000000-0000-4000-8000-000000000001");
    private static final UUID EPOCH = UUID.fromString("10000000-0000-4000-8000-000000000001");
    private static final Duration SHUTDOWN = Duration.ofSeconds(3);

    public static void main(String[] args) throws Exception {
        switch (args[0]) {
            case "cache" -> checkCache();
            case "play" -> checkPlay();
            default -> throw new IllegalArgumentException("Expected cache or play");
        }
    }

    private static void checkCache() throws Exception {
        String host = "127.0.0.1";
        InetAddress loopback = InetAddress.getByName(host);
        try (DatagramSocket receiver = new DatagramSocket(0, loopback);
             UdpTransport sender = new UdpTransport(host, availablePort(loopback), (bytes, remote) -> {}, SHUTDOWN)) {
            receiver.setSoTimeout(250);
            var peer = new Neighbor.Session("R", EPOCH, UUID.randomUUID(),
                    new ControlMessage.Endpoint("R", EPOCH, host, 5002, receiver.getLocalPort(), NodeRole.RELAY));

            long began = System.nanoTime();
            sender.refreshActiveHosts(Set.of(host));
            await(() -> sender.cachedAddresses(host).isPresent(), Duration.ofSeconds(3));
            long firstReady = System.nanoTime();
            require(sender.send(peer, datagram(10)), "initial send was rejected");
            require(receiveSequence(receiver) == 10, "initial packet did not match");
            System.out.printf("CACHE_READY firstObservedMs=%d sequence=10 sent=true received=true%n",
                    TimeUnit.NANOSECONDS.toMillis(firstReady - began));

            await(() -> sender.cachedAddresses(host).isEmpty(), Duration.ofSeconds(63));
            long elapsed = System.nanoTime() - firstReady;
            require(elapsed >= Duration.ofSeconds(59).toNanos(), "expired before expected TTL");
            require(!sender.send(peer, datagram(11)), "send accepted without cached destination");
            try {
                receiveSequence(receiver);
                throw new AssertionError("packet received despite expired-cache refusal");
            } catch (SocketTimeoutException expected) {
                System.out.printf("CACHE_EXPIRED sinceFirstObservedMs=%d sequence=11 sent=false received=false%n",
                        TimeUnit.NANOSECONDS.toMillis(elapsed));
            }

            sender.refreshActiveHosts(Set.of(host));
            await(() -> sender.cachedAddresses(host).isPresent(), Duration.ofSeconds(3));
            require(sender.send(peer, datagram(12)), "send did not recover after refresh");
            require(receiveSequence(receiver) == 12, "packet after refresh did not match");
            System.out.println("CACHE_REFRESHED sequence=12 sent=true received=true");
            sender.requestShutdown();
            require(sender.awaitTermination(SHUTDOWN), "transport workers did not terminate");
        }
        System.out.println("CACHE_PROBE_PASS scope=loopback_transport_only");
    }

    private static byte[] datagram(long sequence) throws Exception {
        return StreamPacket.encode(StreamPacket.fragment(STREAM, EPOCH, sequence, sequence * 100_000,
                new byte[] {1, 2, 3}).getFirst());
    }

    private static int availablePort(InetAddress address) throws Exception {
        try (DatagramSocket candidate = new DatagramSocket(0, address)) {
            return candidate.getLocalPort();
        }
    }

    private static long receiveSequence(DatagramSocket receiver) throws Exception {
        byte[] buffer = new byte[StreamPacket.MAX_DATAGRAM_BYTES];
        DatagramPacket packet = new DatagramPacket(buffer, buffer.length);
        receiver.receive(packet);
        return StreamPacket.decode(buffer, 0, packet.getLength()).frameSeq();
    }

    private static void checkPlay() throws Exception {
        probePlay(false, false);
        probePlay(true, false);
        probePlay(true, true);
        System.out.println("PLAY_PROBE_PASS scope=controlled_catalog_and_control_port");
    }

    private static void probePlay(boolean restoreEntry, boolean keepMetric) throws Exception {
        var requests = new AtomicInteger();
        var client = new StreamingClient((operation, complete) -> {
            requests.incrementAndGet();
            complete.accept(new StreamingClient.Reply(operation.operationId(),
                    StreamingClient.ReplyKind.REFUSED, "CONTROLLED_PORT_REFUSAL"));
        }, VideoPlayer.swingUi(), (state, image) -> {}, SHUTDOWN,
                StreamingClient.CatalogPolicy.TRUST_CONFIRMED_CONTEXT);
        try {
            var stream = new StreamInfo(STREAM, "S", "Controlled catalogue", 1, 10, EPOCH);
            var upstream = new RoutingTable.SessionKey("R", EPOCH, UUID.randomUUID());
            var measured = new StreamCatalog.Entry(stream, RouteState.INACTIVE, Optional.of(new RouteMetric(10, 1)),
                    Optional.of(upstream), false, OptionalLong.of(Duration.ofSeconds(6).toNanos()));
            var unavailable = new StreamCatalog.Entry(stream, RouteState.UNAVAILABLE, Optional.empty(),
                    Optional.empty(), false, OptionalLong.of(Duration.ofSeconds(6).toNanos()));
            require(client.publishCatalog(1, new StreamCatalog.Snapshot(0, Map.of(STREAM, measured))), "initial catalogue rejected");
            require(client.publishCatalog(2, new StreamCatalog.Snapshot(0, Map.of())), "withdrawal projection rejected");
            if (restoreEntry) {
                require(client.publishCatalog(3, new StreamCatalog.Snapshot(0, Map.of(STREAM, keepMetric ? measured : unavailable))),
                        "replacement projection rejected");
            }

            boolean accepted = client.play(STREAM);
            require(accepted == keepMetric, "unexpected Play response");
            require(requests.get() == (keepMetric ? 1 : 0), "unexpected number of control requests");
            require(client.snapshot().admitted().isEmpty(), "controlled port never admits a request");
            System.out.printf("PLAY_DECISION entry=%s metric=%s requested=%s controlRequests=%d admitted=false%n",
                    restoreEntry, keepMetric, accepted, requests.get());
        } finally {
            client.close();
            require(client.awaitTermination(SHUTDOWN), "client resources did not terminate");
        }
    }

    private static void await(BooleanSupplier predicate, Duration budget) throws InterruptedException {
        long end = System.nanoTime() + budget.toNanos();
        while (!predicate.getAsBoolean()) {
            require(System.nanoTime() < end, "probe deadline expired");
            Thread.sleep(10);
        }
    }

    private static void require(boolean condition, String reason) {
        if (!condition) {
            throw new AssertionError(reason);
        }
    }
}
