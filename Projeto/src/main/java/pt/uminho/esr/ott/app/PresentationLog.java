package pt.uminho.esr.ott.app;

import pt.uminho.esr.ott.overlay.Neighbor;
import pt.uminho.esr.ott.overlay.NeighborManager;
import pt.uminho.esr.ott.protocol.ControlMessage;
import pt.uminho.esr.ott.routing.Route;
import pt.uminho.esr.ott.routing.RoutingService;
import pt.uminho.esr.ott.streaming.StreamForwarder;

import java.time.Instant;
import java.time.ZoneOffset;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.UUID;
import java.util.function.Consumer;
import java.util.function.LongSupplier;
import java.util.stream.Collectors;

/** Observational formatting for the interactive console. Raw output has its own path. */
final class PresentationLog
{
    //* === Atributos e Variáveis === *

    private static final DateTimeFormatter UTC = DateTimeFormatter.ofPattern("HH:mm:ss.SSS'Z'")
            .withZone(ZoneOffset.UTC);
    private static final int MAX_ROWS = 8;
    private static final int MAX_TEXT = 230;
    private static final String RESET = "\033[0m";

    private final String node;
    private final boolean color;
    private Map<UUID, String> catalog = Map.of();
    private Map<StreamForwarder.DiscardReason, Long> lastUnattributed = Map.of();

    record Message(String text, boolean error) { }



    //* === Construtor === *

    PresentationLog(String node, boolean color)
    {
        this.node = node;
        this.color = color;
    }



    //* === Formatação === *

    String render(Instant now, String event, boolean error)
    {
        int split = event.indexOf(' ');
        String topic = split < 0 ? event : event.substring(0, split);
        String detail = split < 0 ? "" : event.substring(split);
        String limited = detail.length() <= MAX_TEXT ? detail : detail.substring(0, MAX_TEXT - 3) + "...";
        String label = color ? (error ? "\033[33m" : "\033[36m") + topic + RESET : topic;
        return UTC.format(now) + " " + node + " " + label + limited;
    }


    static Message neighbor(NeighborManager.Event event)
    {
        return switch(event)
        {
            case NeighborManager.NeighborUp up -> new Message("NEIGHBOR_UP " + peer(up.session()), false);
            case NeighborManager.NeighborDown down -> new Message(
                    "NEIGHBOR_DOWN " + peer(down.session()) + " reason=" + down.reason(), false);
            case NeighborManager.RepairStarted repair -> new Message("REPAIR target=" + repair.attempt().targetId()
                    + " via=" + repair.attempt().source().nodeId()
                    + " generation=" + repair.attempt().generation() + " request=" + repair.attempt().requestId(), false);
            case NeighborManager.DiscoveryAccepted discovery -> new Message("DISCOVERY peer=" + discovery.source().nodeId()
                    + " generation=" + discovery.generation() + " candidates=" + discovery.availableCandidateIds().size()
                    + " query=" + discovery.queryId(), false);
            case NeighborManager.Diagnostic diagnostic -> new Message("OVERLAY phase=" + diagnostic.phase()
                    + " reason=" + diagnostic.reason()
                    + diagnostic.session().map(s -> " " + peer(s)).orElseGet(() ->
                            diagnostic.connectionId().map(id -> " session=" + shortId(id)).orElse(""))
                    + diagnostic.remoteMessage().map(m -> " request=" + m.requestId() + " type=" + m.type()).orElse(""), false);
            case NeighborManager.Received received -> control(received);
        };
    }


    private static Message control(NeighborManager.Received received)
    {
        var message = received.message();

        return switch(message.type())
        {
            case ACTIVATE ->
            {
                var activation = (ControlMessage.Activation) message.payload();
                yield new Message("ACTIVATE_RX stream=" + activation.streamId()
                        + " revision=" + activation.revision() + request(received), false);
            }
            case ACTIVATE_ACK ->
            {
                var ack = (ControlMessage.ActivationAck) message.payload();
                yield ack.revision() == 0 ? new Message("ACTIVATE_ACK_RX stream=" + ack.streamId()
                        + " leaseMs=" + ack.grantedLeaseMs() + request(received), false) : null;
            }
            case DEACTIVATE ->
            {
                var prune = (ControlMessage.Deactivation) message.payload();
                yield new Message("DEACTIVATE_RX stream=" + prune.streamId()
                        + " revision=" + prune.revision() + request(received), false);
            }
            case ERROR ->
            {
                var failure = (ControlMessage.ErrorPayload) message.payload();
                yield new Message("PEER_ERROR code=" + failure.code() + request(received)
                        + " relatedType=" + failure.relatedType() + " detail=" + failure.detail(), true);
            }
            default -> null;
        };
    }


    private static String request(NeighborManager.Received received)
    {
        return " " + peer(received.session()) + " request=" + received.message().requestId();
    }


    static Message routeSwitch(RoutingService.SwitchEvent event)
    {
        return new Message("ROUTE_SWITCH " + event.phase() + " stream=" + event.streamId()
                + " " + event.previous().nodeId() + "->" + event.replacement().nodeId()
                + " costUs=" + event.previousCostMicros() + "->" + event.replacementCostMicros()
                + " op=" + shortId(event.operationId()) + " reason=" + event.reason()
                + " elapsedMs=" + event.elapsedNanos() / 1_000_000, false);
    }


    private static String peer(Neighbor.Session session)
    {
        return "peer=" + session.nodeId() + " session=" + shortId(session.connectionId());
    }


    private static String shortId(UUID id)
    {
        return id.toString().substring(0, 8);
    }



    //* === Resumos === *

    void sample(OttApplication.RunningService service, LongSupplier clock, Consumer<Message> emit)
    {
        service.monitoringSnapshot().ifPresent(snapshot ->
                snapshot.links().entrySet().stream().sorted(Map.Entry.comparingByKey()).limit(MAX_ROWS).forEach(entry ->
                {
                    var metrics = entry.getValue();
                    String rtt = metrics.ewmaMicros().isPresent() ? Long.toString(Math.round(metrics.ewmaMicros().getAsDouble())) : "-";
                    String cost = metrics.costMicros().isPresent() ? Long.toString(metrics.costMicros().getAsLong()) : "-";
                    emit.accept(new Message("LINK peer=" + entry.getKey() + " state=" + metrics.state()
                            + " rttUs=" + rtt + " costUs=" + cost + " missed=" + metrics.missedCount(), false));
                }));

        var snapshot = service.routingSnapshot();
        long now = clock.getAsLong();
        var visible = snapshot.catalog().visibleAt(now);
        var next = new TreeMap<UUID, String>();
        visible.entries().entrySet().stream().sorted(Map.Entry.comparingByKey()).limit(MAX_ROWS).forEach(entry ->
        {
            var stream = entry.getValue().info();
            String origin = stream.serverId() + " epoch=" + stream.serverEpoch();
            next.put(entry.getKey(), origin);
            if(!origin.equals(catalog.get(entry.getKey())))
                emit.accept(new Message("CATALOG_SEEN stream=" + entry.getKey() + " origin=" + origin, false));
        });
        catalog.forEach((id, origin) ->
        {
            if(!visible.entries().containsKey(id))
                emit.accept(new Message("CATALOG_GONE stream=" + id + " origin=" + origin, false));
        });
        catalog = next;

        snapshot.forwarding().entrySet().stream().sorted(Map.Entry.comparingByKey()).limit(MAX_ROWS).forEach(entry ->
                entry.getValue().visibleAt(now).ifPresent(path ->
                        service.forwardingMetrics(entry.getKey()).ifPresent(counts ->
                                emit.accept(new Message(flow(path, counts), false)))));

        var unattributed = service.unattributedDiscards();
        if(!unattributed.equals(lastUnattributed) && !unattributed.isEmpty())
            emit.accept(new Message("VIDEO_DISCARDS stream=unknown total=" + discards(unattributed)
                    + dropReasons(unattributed), false));
        lastUnattributed = unattributed;
    }


    private static String flow(Route.Confirmation path, StreamForwarder.ForwardingMetrics counts)
    {
        List<String> destinations = new ArrayList<>(path.downstreams().keySet().stream().sorted().limit(MAX_ROWS).toList());
        if(path.downstreams().size() > MAX_ROWS)
            destinations.add("+" + (path.downstreams().size() - MAX_ROWS));
        if(!path.localConsumers().isEmpty())
            destinations.add("LOCAL");

        return "VIDEO_FLOW stream=" + path.streamId()
                + " from=" + path.upstream().map(Neighbor.Session::nodeId).orElse("LOCAL")
                + " to=" + String.join(",", destinations)
                + " accepted=" + counts.accepted() + " sent=" + counts.sent()
                + " local=" + counts.localDelivered() + " discarded=" + discards(counts.discarded())
                + dropReasons(counts.discarded());
    }


    private static long discards(Map<StreamForwarder.DiscardReason, Long> counts)
    {
        return counts.values().stream().mapToLong(Long::longValue).sum();
    }


    private static String dropReasons(Map<StreamForwarder.DiscardReason, Long> counts)
    {
        if(counts.isEmpty())
            return "";

        return " top=" + counts.entrySet().stream()
                .sorted(Map.Entry.<StreamForwarder.DiscardReason, Long>comparingByValue(Comparator.reverseOrder())
                        .thenComparing(Map.Entry.comparingByKey()))
                .limit(2).map(entry -> entry.getKey() + ":" + entry.getValue()).collect(Collectors.joining(","));
    }
}
