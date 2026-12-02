import java.net.*;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicLong;
import java.util.concurrent.locks.LockSupport;
import pt.uminho.esr.ott.overlay.*;
import pt.uminho.esr.ott.protocol.*;
import pt.uminho.esr.ott.routing.*;
import pt.uminho.esr.ott.streaming.*;

public final class ObservationWindowProbe
{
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


    public static void main(String[] args) throws Exception
    {
        var stream = UUID.randomUUID();
        var epoch = UUID.randomUUID();
        var upstream = session("S0", "127.0.0.1", 30101, NodeRole.SERVER);
        var child = session("C1", "127.0.0.1", 30102, NodeRole.CLIENT);
        var confirmation = relayConfirmation(stream, epoch, upstream, child);
        var entered = new CountDownLatch(1);
        var release = new CountDownLatch(1);
        var sends = new AtomicLong();
        try(var forwarder = new StreamForwarder(() -> snapshot(Map.of(stream, confirmation)),
                (peer, bytes) ->
                {
                    sends.incrementAndGet();
                    entered.countDown();
                    try
                    {
                        if(!release.await(2, TimeUnit.SECONDS))
                            throw new IllegalStateException("Probe release absent");
                    }
                    catch(InterruptedException interrupted)
                    {
                        Thread.currentThread().interrupt();
                        throw new IllegalStateException(interrupted);
                    }
                    return true;
                }, (id, bytes) -> true, 8, () -> NOW,
                host -> Optional.of(List.of(InetAddress.getLoopbackAddress()))))
        {
            try
            {
                byte[] wire = StreamPacket.encode(new StreamPacket(stream, epoch, 1, 1000, 1, 0, 1, new byte[]{1}));
                if(!forwarder.acceptDatagram(wire, new InetSocketAddress("127.0.0.1", 30101))
                        || !entered.await(2, TimeUnit.SECONDS))
                    throw new AssertionError("Expected admitted callback");
                var before = forwarder.metricsSnapshot(stream);
                if(sends.get() != 1 || before.accepted() != 1 || before.sent() != 0)
                    throw new AssertionError("Expected sender=1 but sent=0 before callback return");
                System.out.println("WINDOW_CONFIRMED senderCount=1 accepted=1 sent=0 callbackReturned=false");
                release.countDown();
                long began = System.nanoTime();
                while(forwarder.metricsSnapshot(stream).sent() != 1 && System.nanoTime() - began < 2_000_000_000L)
                {
                    LockSupport.parkNanos(100_000L);
                }
                if(forwarder.metricsSnapshot(stream).sent() != 1 || forwarder.failure().isPresent())
                    throw new AssertionError("Expected metric commit after callback return");
                System.out.println("AFTER_CALLBACK senderCount=1 sent=1 failure=empty");
            }
            finally
            {
                release.countDown();
            }
        }
        System.out.println("PROBE_PASS productionAndHistoricalTestUnmodified=true");
    }
}
