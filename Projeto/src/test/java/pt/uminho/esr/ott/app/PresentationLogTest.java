package pt.uminho.esr.ott.app;

import org.junit.jupiter.api.Test;
import pt.uminho.esr.ott.monitoring.LinkMetrics;
import pt.uminho.esr.ott.monitoring.NetworkMonitor;
import pt.uminho.esr.ott.overlay.Neighbor;
import pt.uminho.esr.ott.overlay.NeighborManager;
import pt.uminho.esr.ott.overlay.NodeRole;
import pt.uminho.esr.ott.protocol.ControlMessage;
import pt.uminho.esr.ott.protocol.ErrorCode;
import pt.uminho.esr.ott.protocol.MessageType;
import pt.uminho.esr.ott.routing.Route;
import pt.uminho.esr.ott.routing.RoutingService;
import pt.uminho.esr.ott.routing.Subscription;
import pt.uminho.esr.ott.streaming.StreamForwarder;

import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.OptionalDouble;
import java.util.OptionalLong;
import java.util.Set;
import java.util.UUID;

import static org.junit.jupiter.api.Assertions.*;

class PresentationLogTest
{
    //* === Atributos e Variáveis === *

    private static final UUID STREAM = UUID.fromString("00000000-0000-4000-8000-000000000001");
    private static final UUID SESSION = UUID.fromString("a897256b-3268-4910-9b03-91aebf111ea1");
    private static final Instant NOW = Instant.parse("2026-12-09T15:42:11.123Z");



    //* === Controlos === *

    @Test
    void formatsPeerEventsAndLimitsTerminalColorsToTheLabel()
    {
        var down = PresentationLog.neighbor(new NeighborManager.NeighborDown(session(), NeighborManager.Reason.TRANSPORT));
        assertEquals("15:42:11.123Z R1 NEIGHBOR_DOWN peer=R2 session=a897256b reason=TRANSPORT",
                new PresentationLog("R1", false).render(NOW, down.text(), down.error()));
        assertEquals("15:42:11.123Z R1 \033[33mPEER_ERROR\033[0m detail=failure",
                new PresentationLog("R1", true).render(NOW, "PEER_ERROR detail=failure", true));
    }


    @Test
    void suppressesProbeAndRenewalChatterAndRetainsRequestOnError()
    {
        UUID request = UUID.randomUUID();
        assertNull(PresentationLog.neighbor(received(MessageType.PROBE_PING, request, new ControlMessage.Probe(1))));
        var renewal = new ControlMessage.ActivationAck(STREAM, UUID.randomUUID(), UUID.randomUUID(), 3, 5_000);
        assertNull(PresentationLog.neighbor(received(MessageType.ACTIVATE_ACK, request, renewal)));
        var initial = new ControlMessage.ActivationAck(STREAM, UUID.randomUUID(), UUID.randomUUID(), 0, 5_000);
        assertTrue(PresentationLog.neighbor(received(MessageType.ACTIVATE_ACK, request, initial)).text()
                .contains("leaseMs=5000 peer=R2 session=a897256b request=" + request));
        var error = PresentationLog.neighbor(received(MessageType.ERROR, request,
                new ControlMessage.ErrorPayload(ErrorCode.PATH_CHANGED, 11, "PATH_CHANGED")));
        assertTrue(error.error());
        assertTrue(error.text().contains("code=PATH_CHANGED peer=R2 session=a897256b request=" + request));
    }


    @Test
    void samplesConfirmationAndExistingCountersWithoutRelabellingThemAsWireReceipts()
    {
        var session = session();
        var confirmation = new Route.Confirmation(STREAM, "S1", UUID.randomUUID(), false, Optional.of(session),
                List.of("S1", "R2", "C1"), Map.of(), Set.of(UUID.randomUUID()),
                Optional.of(new Subscription.Lease(0, 1_000_000_000)), 2);
        var empty = RoutingService.emptySnapshot();
        var snapshot = new RoutingService.Snapshot(0, empty.catalog(), Map.of(), empty.diagnostics(),
                Map.of(STREAM, confirmation));
        var service = new OttApplication.RunningService()
        {
            public Map<String, Neighbor> neighbors() { return Map.of(); }
            public RoutingService.Snapshot routingSnapshot() { return snapshot; }
            public Optional<NetworkMonitor.Snapshot> monitoringSnapshot()
            {
                var metric = new LinkMetrics(session, LinkMetrics.State.MEASURED, OptionalDouble.of(10.3),
                        OptionalLong.of(11), 1, false, OptionalLong.of(0), 0);
                var diagnostics = new NetworkMonitor.Diagnostics(NetworkMonitor.Phase.RUNNING, 1, 0,
                        0, 0, 0, 0, NetworkMonitor.Reason.NONE, Optional.empty(), 0, false);
                return Optional.of(new NetworkMonitor.Snapshot(0, Map.of("R2", metric), diagnostics));
            }
            public Optional<StreamForwarder.ForwardingMetrics> forwardingMetrics(UUID stream)
            {
                assertEquals(STREAM, stream);
                return Optional.of(new StreamForwarder.ForwardingMetrics(9, 0, 8,
                        Map.of(StreamForwarder.DiscardReason.DUPLICATE, 3L)));
            }
            public Map<StreamForwarder.DiscardReason, Long> unattributedDiscards()
            {
                return Map.of(StreamForwarder.DiscardReason.MALFORMED, 1L);
            }
            public void requestShutdown(int reason, Duration budget) { }
            public boolean awaitTermination(Duration budget) { return true; }
            public void close() { }
        };
        var formatter = new PresentationLog("C1", false);
        var lines = new ArrayList<PresentationLog.Message>();
        formatter.sample(service, () -> 1, lines::add);
        var text = lines.stream().map(PresentationLog.Message::text).toList();
        assertEquals(List.of(
                "LINK peer=R2 state=MEASURED rttUs=10 costUs=11 missed=0",
                "VIDEO_FLOW stream=" + STREAM + " from=R2 to=LOCAL accepted=9 sent=0 local=8 discarded=3 top=DUPLICATE:3",
                "VIDEO_DISCARDS stream=unknown total=1 top=MALFORMED:1"), text);
        lines.clear();
        formatter.sample(service, () -> 1_000_000_000, lines::add);
        assertEquals(1, lines.size());
        assertTrue(lines.getFirst().text().startsWith("LINK "));
    }



    //* === Auxiliar === *

    private static Neighbor.Session session()
    {
        UUID instance = UUID.randomUUID();
        return new Neighbor.Session("R2", instance, SESSION,
                new ControlMessage.Endpoint("R2", instance, "10.0.3.20", 5400, 5401, NodeRole.RELAY));
    }


    private static NeighborManager.Received received(MessageType type, UUID request, ControlMessage.Payload payload)
    {
        var session = session();
        return new NeighborManager.Received(session,
                new ControlMessage(2, type, request, session.nodeId(), session.instanceId(), payload));
    }
}
