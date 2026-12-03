package pt.uminho.esr.ott.overlay;

import java.net.InetAddress;
import java.util.List;
import java.util.UUID;
import pt.uminho.esr.ott.protocol.ControlMessage;
import pt.uminho.esr.ott.protocol.MessageType;

import static org.junit.jupiter.api.Assertions.*;
import static pt.uminho.esr.ott.overlay.NeighborManagerTest.*;
import static pt.uminho.esr.ott.overlay.OverlayRecoveryTest.*;

/** Supplemental scenarios against the fixed JAR. All I/O and time here belong to the fixtures. */
public final class V035Controlled
{
    public static void main(String[] args) throws Exception
    {
        emptyIsolation();
        cooldownAcrossLosses();
        for (String variant : List.of("conflict", "changed-endpoint", "refresh-old-expiry", "healthy-winner", "valid"))
            afterDns(variant);
        expiredAtFlush();
    }

    private static void emptyIsolation() throws Exception
    {
        try (var f = new Fixture("Z"))
        {
            f.ready("R");
            int resolves = f.io.resolved.size();
            int connects = f.io.dials.size();
            assertTrue(f.manager.snapshot().isEmpty());
            assertTrue(candidates(f).isEmpty());
            f.timers.advance(NeighborDiscovery.TICK);
            f.pump();
            assertEquals(resolves, f.io.resolved.size());
            assertEquals(connects, f.io.dials.size());
            System.out.println("PASS D01 zero ACTIVE at startup, original bootstrap only");
            var relay = f.inbound("R", UUID.randomUUID(), true);
            var lost = repair(f, "Y", UUID.randomUUID(), 18200, true);
            assertEquals(2, f.manager.snapshot().size());
            lose(f, lost);
            f.timers.advance(NeighborDiscovery.TICK);
            f.pump();
            assertEquals(1, relay.extraWrites.size());
            lose(f, relay);
            f.timers.advance(NeighborDiscovery.TICK);
            f.pump();
            assertTrue(f.manager.snapshot().isEmpty());
            assertEquals(OverlayRecovery.RecoveryReason.NO_CANDIDATE, f.manager.recoveryStatus().reason());
            assertEquals(resolves, f.io.resolved.size());
            assertEquals(connects, f.io.dials.size());
            assertTrue(f.events.stream().noneMatch(NeighborManager.RepairStarted.class::isInstance));
            System.out.println("PASS D18 two losses with unanswered query, NO_CANDIDATE, no new DNS/connect");
        }
    }

    private static void cooldownAcrossLosses()
    {
        try (var h = new NeighborDiscoveryTest.Learning("A", "B"))
        {
            h.down("B");
            var q = h.query();
            h.clock.addAndGet(NeighborDiscovery.QUERY_BUDGET);
            h.learn(q, 9, List.of(NeighborDiscoveryTest.candidate("S", 6000)));
            assertTrue(h.accepted.isEmpty());
            assertTrue(h.service.snapshot().isEmpty());
            assertTrue(h.issues.contains(NeighborDiscovery.Issue.TIMEOUT));
            h.up("B");
            h.down("B");
            h.advance(NeighborDiscovery.COOLDOWN - 1);
            assertEquals(1, h.writes.size());
            h.advance(NeighborDiscovery.TICK);
            assertEquals(2, h.writes.size());
            h.learn(h.writes.getLast(), 1, List.of(NeighborDiscoveryTest.candidate("S", 6000)));
            assertEquals(List.of("S"), h.accepted.getFirst().availableCandidateIds());
            System.out.println("PASS D12/D14/D17 exact query timeout without tick, context reopen preserves cooldown, invalid response did not advance watermark");
        }
    }

    private static void afterDns(String variant) throws Exception
    {
        try (var f = new Fixture("Z"))
        {
            f.ready("R");
            var relay = f.inbound("R", UUID.randomUUID(), true);
            var original = source();
            var target = endpoint("A", UUID.randomUUID(), 18000);
            long started = f.clock.get();
            // Reach the owner-confined cache only to arrange claim changes during isolation.
            // Mutations use CandidateCache.accept, never a forged event or RepairAttempt.
            var learner = NeighborManager.class.getDeclaredField("learner");
            learner.setAccessible(true);
            var field = NeighborDiscovery.class.getDeclaredField("cache");
            field.setAccessible(true);
            var cache = (CandidateCache) field.get(learner.get(f.manager));
            change(f, cache, original, 1, target, started);
            if (variant.equals("refresh-old-expiry"))
                f.clock.set(started + CandidateCache.TTL_NANOS - 500_000_000L);
            lose(f, relay);
            f.io.holdDns = true;
            f.timers.advance(NeighborDiscovery.TICK);
            f.pump();
            var attempt = f.events.stream().filter(NeighborManager.RepairStarted.class::isInstance)
                    .map(NeighborManager.RepairStarted.class::cast).toList().getFirst().attempt();
            assertEquals(started, attempt.queryStartedNanos());
            var dns = List.copyOf(f.io.jobs.values()).getLast();
            assertFalse(dns.isDone());
            int before = f.io.dials.size();
            var changed = endpoint("A", target.instanceId(), 18010);
            switch (variant)
            {
                case "conflict" -> {
                    change(f, cache, source(), 1, changed, f.clock.get());
                    assertEquals(CandidateCache.CandidateState.CONFLICT, candidates(f).getFirst().state());
                }
                case "changed-endpoint" -> {
                    change(f, cache, original, 2, changed, f.clock.get());
                    var view = candidates(f).getFirst();
                    assertEquals(CandidateCache.CandidateState.AVAILABLE, view.state());
                    assertEquals(18010, view.endpoint().orElseThrow().controlPort());
                }
                case "refresh-old-expiry" -> {
                    change(f, cache, original, 2, target, f.clock.get());
                    f.clock.set(started + CandidateCache.TTL_NANOS);
                    var view = candidates(f).getFirst();
                    assertEquals(CandidateCache.CandidateState.AVAILABLE, view.state());
                    assertEquals(2, view.sources().getFirst().generation());
                }
                case "healthy-winner" -> {
                    var winner = repair(f, "Y", UUID.randomUUID(), 18200, true);
                    assertEquals(winner.id(), f.manager.snapshot().get("Y").connectionId());
                }
                case "valid" -> assertEquals(18000, candidates(f).getFirst().endpoint().orElseThrow().controlPort());
                default -> throw new AssertionError(variant);
            }
            // Complete the actual resolver callback without advancing or dispatching a periodic tick.
            dns.complete(InetAddress.getLoopbackAddress());
            f.pump();
            assertEquals(before + (variant.equals("valid") ? 1 : 0), f.io.dials.size());
            if (variant.equals("valid"))
                assertEquals(18000, f.io.dials.getLast().remote().getPort());
            else if (variant.equals("healthy-winner"))
                assertEquals("Y", f.manager.snapshot().keySet().iterator().next());
            else
                assertTrue(f.manager.snapshot().isEmpty());
            if (variant.equals("refresh-old-expiry"))
                assertEquals(OverlayRecovery.RecoveryReason.EXPIRED, f.manager.recoveryStatus().reason());
            if (variant.equals("conflict") || variant.equals("changed-endpoint"))
                assertEquals(OverlayRecovery.RecoveryReason.CONFLICT, f.manager.recoveryStatus().reason());
            System.out.printf("PASS D19 %s no tick, connect before=%d after=%d%n", variant, before, f.io.dials.size());
        }
    }

    private static CandidateCache.SourceKey source()
    {
        return new CandidateCache.SourceKey("FIXTURE", UUID.randomUUID(), UUID.randomUUID(), UUID.randomUUID());
    }

    private static void change(Fixture f, CandidateCache cache, CandidateCache.SourceKey source,
            long generation, ControlMessage.Endpoint endpoint, long started)
    {
        assertTrue(f.owner.offer(() -> cache.accept(source, generation, List.of(endpoint), started, f.clock.get())));
        f.pump();
    }

    private static void expiredAtFlush() throws Exception
    {
        try (var f = new Fixture("Z"))
        {
            f.ready("R");
            var remote = UUID.randomUUID();
            var relay = f.inbound("R", remote, true);
            learn(f, relay, remote, "A");
            long started = candidates(f).getFirst().sources().getFirst().queryStartedNanos();
            f.clock.set(started + CandidateCache.TTL_NANOS - 500_000_000L);
            lose(f, relay);
            f.timers.advance(NeighborDiscovery.TICK);
            f.pump();
            var channel = outgoing(f, false);
            assertEquals(MessageType.REPAIR_HELLO, channel.last().type());
            var hello = channel.last().requestId();
            f.message(channel, new ControlMessage(MessageType.HELLO_OK, hello, "A", UUID.randomUUID(), new ControlMessage.HelloOk(3)));
            assertTrue(f.manager.snapshot().isEmpty());
            assertTrue(channel.open);
            f.clock.set(started + CandidateCache.TTL_NANOS);
            channel.written();
            f.pump();
            assertFalse(channel.open);
            assertTrue(f.manager.snapshot().isEmpty());
            assertEquals(1, f.ups());
            System.out.println("PASS D20 TTL expires after HELLO_OK but before physical flush, no late promotion");
        }
    }
}
