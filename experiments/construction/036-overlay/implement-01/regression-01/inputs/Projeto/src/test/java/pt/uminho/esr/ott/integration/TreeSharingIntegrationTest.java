package pt.uminho.esr.ott.integration;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.Timeout;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;
import java.awt.image.BufferedImage;
import java.io.ByteArrayOutputStream;
import java.net.DatagramSocket;
import java.net.ServerSocket;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicReference;
import java.util.function.BooleanSupplier;
import pt.uminho.esr.ott.bootstrap.BootstrapServer;
import pt.uminho.esr.ott.config.*;
import pt.uminho.esr.ott.overlay.*;
import pt.uminho.esr.ott.protocol.ProtocolException;
import pt.uminho.esr.ott.routing.*;
import pt.uminho.esr.ott.server.StreamingServer;
import pt.uminho.esr.ott.streaming.*;
import pt.uminho.esr.ott.transport.UdpTransport;
import javax.imageio.ImageIO;

@Timeout(40)
class TreeSharingIntegrationTest
{
    //* === Atributos e Variáveis === *
    private static final UUID STREAM = new UUID(7, 1);
    private record Packet(UUID stream, UUID epoch, long sequence, int fragment) { }
    private record Edge(String peer, Packet packet) { }



    //* === Oraculos === *

    @Test
    void I18_I19_oneWireCopyPerSharedEdgeAndLastConsumerPrunes(@TempDir Path directory) throws Exception
    {
        var image = new BufferedImage(16, 16, BufferedImage.TYPE_INT_RGB);
        var jpeg = new ByteArrayOutputStream();
        assertTrue(ImageIO.write(image, "JPEG", jpeg));
        image.flush();
        assertTrue(jpeg.size() <= StreamPacket.MAX_PAYLOAD_BYTES);
        var file = new ByteArrayOutputStream();
        file.write(String.format("%05d", jpeg.size()).getBytes(StandardCharsets.US_ASCII));
        file.write(jpeg.toByteArray());
        Path media = directory.resolve("wire.Mjpeg");
        Files.write(media, file.toByteArray());
        var graph = new LinkedHashMap<String,TopologyConfiguration.Node>();
        for(String id : List.of("S", "R", "C1", "C2"))
        {
            NodeRole role = id.equals("S") ? NodeRole.SERVER : id.equals("R") ? NodeRole.RELAY : NodeRole.CLIENT;
            Set<String> neighbors = id.equals("R") ? Set.of("S", "C1", "C2") : Set.of("R");
            graph.put(id, new TopologyConfiguration.Node(id, "127.0.0.1", tcpPort(), udpPort(), role, neighbors));
        }
        int bootstrapPort = tcpPort();
        var topology = new TopologyConfiguration(directory.resolve("topology"), graph);
        var bootstrapConfig = new NodeConfiguration(directory.resolve("B"), "B", NodeRole.BOOTSTRAP,
                "127.0.0.1", "127.0.0.1", bootstrapPort, 0, Optional.empty(),
                Optional.of(topology.sourceFile()), Optional.empty(), Optional.empty(), Optional.of(topology),
                List.of(), RuntimeConfiguration.defaults());
        List<LiveNode> nodes = new ArrayList<>();
        try(var bootstrap = new BootstrapServer(bootstrapConfig))
        {
            try
            {
                for(var entry : graph.values())
                {
                    var config = configuration(entry, bootstrapPort, media);
                    var node = new LiveNode(config);
                    nodes.add(node);
                    node.node.start().toCompletableFuture().get(5, java.util.concurrent.TimeUnit.SECONDS);
                }
                var source = nodes.get(0);
                var relay = nodes.get(1);
                var first = nodes.get(2);
                var second = nodes.get(3);
                await(() -> first.node.routingSnapshot().routes().containsKey(STREAM)
                        && first.node.routingSnapshot().routes().get(STREAM).selectedMetric().isPresent()
                        && second.node.routingSnapshot().routes().containsKey(STREAM)
                        && second.node.routingSnapshot().routes().get(STREAM).selectedMetric().isPresent());
                first.subscribe();
                second.subscribe();
                await(() -> first.received.size() >= 5 && second.received.size() >= 5);
                Set<Packet> common = new java.util.HashSet<>(first.received.keySet());
                common.retainAll(second.received.keySet());
                assertTrue(common.size() >= 3);
                assertEquals(Set.of("R"), source.node.routingSnapshot().forwarding().get(STREAM).downstreams().keySet());
                assertEquals(Set.of("C1", "C2"), relay.node.routingSnapshot().forwarding().get(STREAM).downstreams().keySet());
                for(Packet packet : common)
                {
                    assertEquals(1, source.sent.get(new Edge("R", packet)).get());
                    assertEquals(1, relay.sent.get(new Edge("C1", packet)).get());
                    assertEquals(1, relay.sent.get(new Edge("C2", packet)).get());
                    assertEquals(1, first.received.get(packet).get());
                    assertEquals(1, second.received.get(packet).get());
                }
                first.release();
                await(() -> relay.node.routingSnapshot().forwarding().get(STREAM).downstreams().keySet().equals(Set.of("C2")));
                int before = second.received.size();
                await(() -> second.received.size() >= before + 3);
                second.release();
                await(() -> !source.node.routingSnapshot().forwarding().containsKey(STREAM));
                assertTrue(source.server.failure().isEmpty());
                System.out.println("WIRE_SHARING_PASS commonFrames=" + common.size()
                        + " sourceEdgeCopies=1 relayEdgeCopies=1 actualTCP=true actualUDP=true lastPrune=true");
            }
            finally
            {
                java.util.Collections.reverse(nodes);
                for(LiveNode node : nodes)
                {
                    node.close();
                }
            }
        }
    }



    //* === Auxiliar === *

    private static int tcpPort() throws Exception
    {
        try(var socket = new ServerSocket(0))
        {
            return socket.getLocalPort();
        }
    }


    private static int udpPort() throws Exception
    {
        try(var socket = new DatagramSocket(0))
        {
            return socket.getLocalPort();
        }
    }


    private static NodeConfiguration configuration(TopologyConfiguration.Node node, int bootstrap, Path media)
    {
        List<StreamConfiguration> streams = node.role() == NodeRole.SERVER
                ? List.of(new StreamConfiguration(media, STREAM, "S", "wire", media, 10, true)) : List.of();
        return new NodeConfiguration(media, node.nodeId(), node.role(), "127.0.0.1", "127.0.0.1",
                node.controlPort(), node.dataPort(), Optional.of(new NodeConfiguration.BootstrapContact("127.0.0.1", bootstrap)),
                Optional.empty(), Optional.empty(), node.role() == NodeRole.SERVER ? Optional.of(media.getParent()) : Optional.empty(), Optional.empty(), streams,
                RuntimeConfiguration.defaults());
    }


    private static Packet packet(byte[] bytes)
    {
        try
        {
            var value = StreamPacket.decode(bytes);
            return new Packet(value.streamId(), value.sessionId(), value.frameSeq(), value.fragmentIndex());
        }
        catch(ProtocolException invalid)
        {
            return fail(invalid);
        }
    }


    private static void await(BooleanSupplier condition) throws Exception
    {
        long began = System.nanoTime();
        while(!condition.getAsBoolean())
        {
            assertTrue(System.nanoTime() - began < Duration.ofSeconds(15).toNanos(), "Live overlay condition timeout");
            Thread.sleep(5);
        }
    }


    private static final class LiveNode implements AutoCloseable, OverlayNode.LocalClientBinding
    {
        private final OverlayNode node;
        private final StreamForwarder forwarder;
        private final UdpTransport udp;
        private final StreamingServer server;
        private final Map<Edge,AtomicInteger> sent = new ConcurrentHashMap<>();
        private final Map<Packet,AtomicInteger> received = new ConcurrentHashMap<>();
        private final List<RoutingService.ClientReceipt> receipts = new CopyOnWriteArrayList<>();
        private volatile RoutingService.LocalClientAccess access;
        private volatile OverlayNode.OwnerAccess owner;
        private final UUID token = UUID.randomUUID();

        LiveNode(NodeConfiguration config) throws Exception
        {
            var nodeRef = new AtomicReference<OverlayNode>();
            var forwarderRef = new AtomicReference<StreamForwarder>();
            udp = new UdpTransport("127.0.0.1", config.dataPort(), (bytes, remote) ->
            {
                var target = forwarderRef.get();
                if(target != null)
                    target.acceptDatagram(bytes, remote);
            });
            forwarder = StreamForwarder.withTrustedLocalDelivery(
                    () -> nodeRef.get() == null ? RoutingService.emptySnapshot() : nodeRef.get().routingSnapshot(),
                    (peer, bytes) ->
                    {
                        boolean result = udp.send(peer, bytes);
                        if(result)
                            sent.computeIfAbsent(new Edge(peer.nodeId(), packet(bytes)), ignored -> new AtomicInteger()).incrementAndGet();
                        return result;
                    }, envelope ->
                    {
                        received.computeIfAbsent(packet(envelope.bytes()), ignored -> new AtomicInteger()).incrementAndGet();
                        return true;
                    }, 256, System::nanoTime, udp::cachedAddresses);
            forwarderRef.set(forwarder);
            udp.preResolveHost("127.0.0.1");
            await(() -> udp.cachedAddresses("127.0.0.1").isPresent());
            if(config.role() == NodeRole.SERVER)
            {
                var prepared = StreamingServer.prepare(StreamingServer.SourcePlan.fromConfiguration(config),
                        StreamingServer.SourceHandle::open, new AtomicBoolean(), System::nanoTime);
                server = new StreamingServer(prepared, emission -> forwarder.injectLocalFrame(emission)
                        ? StreamingServer.FrameAdmission.ADMITTED : StreamingServer.FrameAdmission.REFUSED,
                        cause -> fail(cause), System::nanoTime);
                node = OverlayNode.withLocalSources(config, UUID.randomUUID(), event -> { }, event -> { }, server.localSourceBinding());
            }else{
                server = null;
                node = config.role() == NodeRole.CLIENT
                        ? OverlayNode.withLocalClient(config, UUID.randomUUID(), event -> { }, event -> { }, this)
                        : new OverlayNode(config, UUID.randomUUID(), event -> { });
            }
            nodeRef.set(node);
        }

        public RoutingService.LocalClientListener listener()
        {
            return new RoutingService.LocalClientListener()
            {
                public void onProjectionOnOwner(RoutingService.ClientProjection value) { }
                public void onReceiptOnOwner(RoutingService.ClientReceipt receipt)
                {
                    receipts.add(receipt);
                }
                public void onStoppedOnOwner() { }
            };
        }
        public void bindOnOwner(RoutingService.LocalClientAccess access, OverlayNode.OwnerAccess owner)
        {
            this.owner = owner;
            this.access = access;
        }
        void subscribe() throws Exception { operation(RoutingService.ClientAction.SUBSCRIBE); }
        void release() throws Exception { operation(RoutingService.ClientAction.RELEASE); }
        void operation(RoutingService.ClientAction action) throws Exception
        {
            await(() -> access != null);
            UUID operation = UUID.randomUUID();
            assertTrue(owner.offer(() -> access.requestOnOwner(new RoutingService.ClientCommand(operation, action, STREAM, token, 0))));
            await(() -> receipts.stream().anyMatch(receipt -> receipt.operationId().equals(operation)));
            assertEquals(action == RoutingService.ClientAction.SUBSCRIBE ? RoutingService.ClientReplyKind.ADMITTED
                    : RoutingService.ClientReplyKind.RELEASED, receipts.getLast().kind());
        }
        public void close()
        {
            long began = System.nanoTime();
            var budget = StreamingServer.ShutdownBudget.start(began, Duration.ofSeconds(3));
            if(server != null)
                server.requestShutdown(budget);
            node.requestShutdown(0, Duration.ofSeconds(3));
            forwarder.requestShutdown();
            udp.requestShutdown();
            assertTrue(node.awaitTermination(Duration.ofNanos(Math.max(0, 3_000_000_000L - (System.nanoTime() - began)))));
            if(server != null)
                assertTrue(server.awaitTermination(budget).complete());
            assertTrue(forwarder.awaitTermination(Duration.ofNanos(Math.max(0, 3_000_000_000L - (System.nanoTime() - began)))));
            assertTrue(udp.awaitTermination(Duration.ofNanos(Math.max(0, 3_000_000_000L - (System.nanoTime() - began)))));
        }
    }
}
