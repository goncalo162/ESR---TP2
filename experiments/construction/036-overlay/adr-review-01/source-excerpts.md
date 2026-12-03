# IMP-036 — static source/API evidence;not execution tests

## Existing loss reasons

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java:17` · SHA-256 `e7ddc13d1e580dbc909e3b7ce2eb34a068a309c7a66156fd911bce7368862bd6`

```text
   17     private static final UUID ZERO = new UUID(0, 0);
   18     public enum Phase { NOT_STARTED, DISCOVERING, READY, FAILED, CLOSED }
   19     public enum Reason { REMOTE_REJECTION, CONTEXT, TRANSPORT, TIMEOUT, RESOURCE_LIMIT,
   20         SHUTDOWN, LEAVE, CONSUMER_FAILURE, STALE, REQUIRED_DISCOVERY_MISSING, UNSUPPORTED_VERSION,
   21         INVALID_HANDSHAKE, DISCOVERY_BACKPRESSURE, DISCOVERY_TIMEOUT, DISCOVERY_STALE,
   22         DISCOVERY_INVALID_CONTENT, DISCOVERY_RATE_LIMIT, DISCOVERY_REMOTE_ERROR,
   23         DISCOVERY_WRITE_FAILED, DISCOVERY_GENERATION_EXHAUSTED, DISCOVERY_CACHE_REJECTION }
```

## Stop before local down

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java:41` · SHA-256 `e7ddc13d1e580dbc909e3b7ce2eb34a068a309c7a66156fd911bce7368862bd6`

```text
   41     public synchronized CompletionStage<ShutdownReport> requestShutdown(int reason, Duration remainingBudget) {
   42         Objects.requireNonNull(remainingBudget);
   43         if (reason < 0 || reason > 1 || remainingBudget.isNegative())
   44             throw new IllegalArgumentException("Leave reason 0/1 and nonnegative budget required");
   45         final long nanos;
   46         try { nanos = remainingBudget.toNanos(); }
   47         catch (ArithmeticException e) { throw new IllegalArgumentException("Budget overflow", e); }
   48         if (shutdownResult != null) return shutdownView;
   49         shutdownResult = new CompletableFuture<>(); shutdownView = shutdownResult.minimalCompletionStage();
   50         notificationStarted = now();
   51         notificationTotalBudget = Math.min(nanos, plan.config.runtime().control().shutdownTimeout().toNanos());
   52         notificationBudget = notificationTotalBudget / 2;
   53         draining.set(true);
   54         if (!launched || stopping.get() || notificationBudget == 0) {
   55             requestClose(); publishShutdown(LeaveOutcome.ABORTED); return shutdownView;
   56         }
   57         if (!post(() -> beginShutdown(reason), true)) {
   58             requestClose();
   59             // No notification event was admitted, so there is no owner-owned attempt map to read.
   60             shutdownResult.complete(new ShutdownReport(List.of(), false));
   61         }
   62         return shutdownView;
   63     }
   64     private void beginShutdown(int reason) {
   65         if(recovery!=null)recovery.requestClose(0);
   66         if(learner!=null)learner.close();
   67         cancel(initialSlot); initialSlot = null;
   68         if (discovery != null) retire(discovery);
   69         for (var p : peers.values()) {
   70             cancel(p.slot); p.slot = null;
   71             if (p.attempt != null) retire(p.attempt);
   72         }
   73         for (var c : List.copyOf(contexts.values())) {
   74             cancel(c.deadline); c.deadline = null;
   75             if (!c.bootstrap && c.active && c.peer != null && c.peer.context == c
   76                     && c.peer.session != null && c.channel.id().equals(c.peer.session.connectionId())
   77                     && Objects.equals(c.remoteInstance, c.peer.session.instanceId()))
   78                 leaveResults.put(c.peer.session, null);
   79             else finish(c, Reason.SHUTDOWN, null);
```

## Existing event algebra

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java:121` · SHA-256 `e7ddc13d1e580dbc909e3b7ce2eb34a068a309c7a66156fd911bce7368862bd6`

```text
  121     public interface Observer { void onEvent(Event event); }
  122     public sealed interface Event permits NeighborUp, NeighborDown, Received, Diagnostic, RepairStarted {}
  123     /** One bounded provenance event per admitted local repair operation, never a cache dump. */
  124     public record RepairStarted(OverlayRecovery.RepairAttempt attempt) implements Event {
  125         public RepairStarted { Objects.requireNonNull(attempt); }
  126     }
  127     public record NeighborUp(Neighbor.Session session) implements Event {
  128         public NeighborUp { Objects.requireNonNull(session); }
  129     }
  130     public record NeighborDown(Neighbor.Session session, Reason reason) implements Event {
  131         public NeighborDown { Objects.requireNonNull(session); Objects.requireNonNull(reason); }
  132     }
  133     public record Received(Neighbor.Session session, ControlMessage message) implements Event {
  134         public Received { Objects.requireNonNull(session); Objects.requireNonNull(message); }
  135     }
  136     public record Diagnostic(Phase phase, Reason reason, Optional<UUID> attemptId,
  137             Optional<UUID> connectionId, Optional<Neighbor.Session> session,
  138             Optional<ControlMessage> remoteMessage) implements Event {
  139         public Diagnostic {
  140             Objects.requireNonNull(phase); Objects.requireNonNull(reason); Objects.requireNonNull(attemptId);
  141             Objects.requireNonNull(connectionId); Objects.requireNonNull(session); Objects.requireNonNull(remoteMessage);
  142         }
```

## Owner/DNS/network ports

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java:155` · SHA-256 `e7ddc13d1e580dbc909e3b7ce2eb34a068a309c7a66156fd911bce7368862bd6`

```text
  155     public interface Registration { void remove(); }
  156     public interface SerialOwner extends AutoCloseable {
  157         int capacity(); boolean isOwnerThread(); boolean offer(Runnable event);
  158         Registration onStop(Runnable cleanup); void fail(Throwable cause); void requestClose();
  159         boolean awaitTermination(Duration timeout); @Override void close();
  160     }
  161     public static SerialOwner createSerialOwner(int capacity) { return new Owner(capacity); }
  162     interface Channel {
  163         UUID id(); boolean isOpen(); Connection.SendResult send(ControlMessage message);
  164         CompletableFuture<Void> sendAndFlush(ControlMessage message); void close();
  165         Connection.ExtensionEnqueue trySendExtension(ControlMessage message);
  166     }
  167     interface Ticket { void cancel(); }
  168     interface Deadlines {
  169         void limit(int maxPhysicalTickets); Ticket schedule(Runnable task, long delayNanos);
  170         Ticket periodic(Runnable task,long intervalNanos);
  171         void requestClose(); boolean awaitTermination(Duration timeout);
  172     }
  173     interface Jitter { long choose(long minInclusive, long maxInclusive); }
  174     interface Resolver {
  175         CompletableFuture<InetAddress> resolve(UUID jobId, String configuredHost); void retire(UUID jobId);
  176     }
  177     interface Sink {
  178         void opened(Channel channel, long observedAt);
  179         void message(Channel channel, ControlMessage message, long observedAt);
  180         void closed(Channel channel, Connection.CloseReason reason, long observedAt);
  181         void rejected(Channel channel,MessageCodec.RejectedExtraContent rejection,long observedAt);
  182         void protocolError(Channel channel,ProtocolException error,long observedAt);
  183     }
  184     interface Network {
  185         CompletableFuture<InetSocketAddress> open(InetSocketAddress bind, Transport.Options options, Sink sink);
  186         CompletableFuture<Channel> connect(InetSocketAddress remote); int reservations();
  187         void requestClose(); boolean awaitTermination(Duration timeout);
  188     }
  189     interface IoServices {
  190         Resolver resolver(); Network network(); void requestClose(); boolean awaitTermination(Duration timeout);
```

## Public candidate view

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java:308` · SHA-256 `e7ddc13d1e580dbc909e3b7ce2eb34a068a309c7a66156fd911bce7368862bd6`

```text
  308     public CompletionStage<List<CandidateCache.CandidateView>> candidates() {
  309         if(!cacheCommands.tryAcquire())return CompletableFuture.failedStage(new RejectedExecutionException("Four cache commands maximum"));
  310         var result=command(List.<CandidateCache.CandidateView>of(),()->learner==null?List.<CandidateCache.CandidateView>of():learner.snapshot());
  311         result.whenComplete((v,e)->cacheCommands.release());return result;
```

## Current Session and serial post

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java:332` · SHA-256 `e7ddc13d1e580dbc909e3b7ce2eb34a068a309c7a66156fd911bce7368862bd6`

```text
  332     private Peer current(Neighbor.Session expected) {
  333         var peer = peers.get(expected.nodeId());
  334         return peer != null && expected.equals(peer.session) ? peer : null;
  335     }
  336     private <T> CompletionStage<T> command(T closedValue, java.util.function.Supplier<T> operation) {
  337         if (stopping.get() || draining.get() || !launched) return CompletableFuture.completedStage(closedValue);
  338         if (!commandSlots.tryAcquire()) {
  339             fatal(new RejectedExecutionException("Command capacity"));
  340             return CompletableFuture.failedStage(new RejectedExecutionException("Command capacity"));
  341         }
  342         var result = new CompletableFuture<T>(); commands.add(result);
  343         result.whenComplete((v, e) -> { commands.remove(result); commandSlots.release(); });
  344         if (!post(() -> { if (!result.isDone()) result.complete(draining.get() ? closedValue : operation.get()); }, true)) result.complete(closedValue);
  345         return result.minimalCompletionStage();
  346     }
  347     private void postOrClose(Channel channel, Runnable event) { if (!post(event)) channel.close(); }
  348     private void postFrameOrClose(Channel channel,Runnable event) {
  349         // Stop application admissions during the notification phase, but leave
  350         // healthy sockets alive until NODE_LEAVE has actually written/flushed.
  351         if(!post(event) && !draining.get())channel.close();
  352     }
  353     private boolean post(Runnable event) { return post(event, false); }
  354     private boolean post(Runnable event, boolean lifecycle) {
  355         var target = owner;
  356         if (stopping.get() || target == null || draining.get() && !lifecycle) return false;
  357         if (target.offer(() -> {
  358             if (stopping.get()) { cleanup(); return; }
  359             if (draining.get() && !lifecycle) return;
  360             try { event.run(); } catch (RuntimeException e) { fatal(e); }
  361         })) return true;
  362         fatal(new RejectedExecutionException("Serial event capacity exceeded")); return false;
  363     }
  364     private void fatal(Throwable cause) {
  365         failure.compareAndSet(null, cause);
  366         started.completeExceptionally(cause);
  367         requestClose();
  368         var target = owner; if (target != null) target.fail(cause);
  369     }
  370     private void emit(Event event) {
  371         try { observer.onEvent(event); }
  372         catch (RuntimeException e) { fatal(new IllegalStateException("Observer failed", e)); }
  373     }
```

## Committed active projection

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java:395` · SHA-256 `e7ddc13d1e580dbc909e3b7ce2eb34a068a309c7a66156fd911bce7368862bd6`

```text
  395     private void publish() {
  396         var active = new LinkedHashMap<String, Neighbor.Session>();
  397         var all = new LinkedHashMap<String, Neighbor>();
  398         for (var p : peers.values()) {
  399             if (p.session != null) active.put(p.configured.nodeId(), p.session);
  400             all.put(p.configured.nodeId(), new Neighbor(p.configured.nodeId(), p.configured,
  401                     p.state, Optional.ofNullable(p.session), p.delay));
  402         }
  403         var status=new LinkedHashMap<String,PeerStatus>();
  404         for(var p:peers.values())status.put(p.configured.nodeId(),new PeerStatus(p.capability,p.currentReason,
  405                 Optional.ofNullable(p.lastConfirmed),p.observedVersion,p.supported,p.required,p.selected,p.delay));
  406         peerStatusView=Map.copyOf(status);
  407         activeView = Map.copyOf(active); diagnosticView = Map.copyOf(all);
```

## DNS callback missing repair eligibility guard

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java:471` · SHA-256 `e7ddc13d1e580dbc909e3b7ce2eb34a068a309c7a66156fd911bce7368862bd6`

```text
  471     private boolean live(Attempt a) {
  472         return !draining.get() && a.live && (a.peer == null ? phase == Phase.DISCOVERING && discovery == a
  473                 : phase == Phase.READY && a.peer.attempt == a);
  474     }
  475     private void discover() {
  476         if (phase != Phase.DISCOVERING || discovery != null) return;
  477         discovery = new Attempt(null);
  478         resolve(discovery, plan.config.bootstrap().orElseThrow().host(), plan.config.bootstrap().orElseThrow().port());
  479     }
  480     private void dialPeer(Peer p) {
  481         if (phase != Phase.READY || p.session != null || p.attempt != null || !initiates(p)) return;
  482         // Logically retired native dials remain reserved until their native completion.
  483         if (nativeDials.values().stream().anyMatch(a -> a.peer == p)) { retry(p); return; }
  484         p.attempt = new Attempt(p); p.state = Neighbor.State.CONNECTING; publish();
  485         resolve(p.attempt, p.configured.host(), p.configured.controlPort());
  486     }
  487     private boolean initiates(Peer peer) { return plan.local.nodeId().compareTo(peer.configured.nodeId()) < 0; }
  488     private void phaseSlot(Attempt a, Slot slot) {
  489         if (a.peer == null) { cancel(initialSlot); initialSlot = slot; }
  490         else { cancel(a.peer.slot); a.peer.slot = slot; }
  491     }
  492     private void armConnectPhase(Attempt a) {
  493         a.connectBegan=now();
  494         // Dynamic attempts already have the shared recovery tick; do not charge an extra timer per candidate.
  495         if(a.repair==null)phaseSlot(a,schedule(connectBudget(),()->{if(live(a))attemptFailed(a,Reason.TIMEOUT,null);}));
  496     }
  497     private void resolve(Attempt a, String host, int port) {
  498         long began = now(); a.job = UUID.randomUUID();
  499         armConnectPhase(a);
  500         io.resolver().resolve(a.job, host).whenComplete((address, error) -> post(() -> {
  501             if (!live(a)) return;
  502             io.resolver().retire(a.job); a.job = null;
  503             if (error != null || expired(began, connectBudget())) {
  504                 attemptFailed(a, error == null ? Reason.TIMEOUT : error instanceof RejectedExecutionException
  505                         ? Reason.RESOURCE_LIMIT : Reason.TRANSPORT, null); return;
  506             }
  507             armConnectPhase(a);
  508             if (nativeDials.size() >= plan.options.maxConnections()) { attemptFailed(a, Reason.RESOURCE_LIMIT, null); return; }
  509             nativeDials.put(a.id, a);
  510             io.network().connect(new InetSocketAddress(address, port)).whenComplete((ch, dialError) -> {
  511                 long observed = now();
  512                 if (stopping.get()) { if (ch != null) ch.close(); return; }
  513                 if (!post(() -> dialResult(a, ch, dialError, observed)) && ch != null) ch.close();
  514             });
  515         }));
```

## Existing guard before HELLO

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java:577` · SHA-256 `e7ddc13d1e580dbc909e3b7ce2eb34a068a309c7a66156fd911bce7368862bd6`

```text
  577     private void beginOutbound(Context c) {
  578         // DNS/dial callbacks can arrive after a claim expires but before the shared tick runs.
  579         if(c.attempt!=null && c.attempt.repair!=null && !recovery.eligible(c.attempt.repair,now())) {
  580             finish(c,Reason.TIMEOUT,null);return;
  581         }
  582         c.request = c.attempt!=null && c.attempt.repair!=null?c.attempt.repair.requestId():UUID.randomUUID(); c.sent = true;
  583         var type = c.bootstrap ? MessageType.REGISTER : c.helloType;
  584         write(c, new ControlMessage(type, c.request, plan.local.nodeId(), instance,
  585                 c.bootstrap?new ControlMessage.EndpointPayload(plan.local):new ControlMessage.Hello(plan.local,3,3)), false);
```

## Leave and discovery receive

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java:633` · SHA-256 `e7ddc13d1e580dbc909e3b7ce2eb34a068a309c7a66156fd911bce7368862bd6`

```text
  633     private void handle(Context c, ControlMessage m, long at) {
  634         if (!c.active && expired(c.openedAt, budget(c))) { finish(c, Reason.TIMEOUT, null); return; }
  635         if (!envelope(m)) { contextFailure(c, m); return; }
  636         if (c.bootstrap) { discoveryReply(c, m); return; }
  637         if (c.active) {
  638             if (!identity(c, m)) { contextFailure(c, m); return; }
  639             if (m.type() == MessageType.NODE_LEAVE && m.payload() instanceof ControlMessage.Leave) finish(c, Reason.LEAVE, null);
  640             else if(extra(m.type())) {
  641                 if(learner==null||!learner.receive(c.peer.session,m,at))contextFailure(c,m);
  642             }
  643             else if (application(m.type())) {
  644                 if(m.type()==MessageType.ERROR && learner!=null)learner.error(c.peer.session,m);
  645                 emit(new Received(c.peer.session, m));
  646             }
  647             else contextFailure(c, m);
```

## Shared owner and tick wiring

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java:731` · SHA-256 `e7ddc13d1e580dbc909e3b7ce2eb34a068a309c7a66156fd911bce7368862bd6`

```text
  731         learner=new NeighborDiscovery(plan.config,instance,peers.entrySet().stream().collect(
  732                 java.util.stream.Collectors.toMap(Map.Entry::getKey,e->e.getValue().configured)),clock,new NeighborDiscovery.Host() {
  733             public boolean post(Runnable task){return NeighborManager.this.post(task);}
  734             public Map<String,Neighbor.Session> active(){return activeView;}
  735             public Connection.ExtensionEnqueue enqueue(Neighbor.Session session,ControlMessage message) {
  736                 var p=current(session);
  737                 return p==null?Connection.refused(Connection.ExtensionStatus.CLOSED):p.context.channel.trySendExtension(message);
  738             }
  739             public void recoveryTick(long now){
  740                 for(var p:List.copyOf(peers.values())) {var a=p.attempt;
  741                     if(a!=null && a.repair!=null && a.context==null && live(a) && expired(a.connectBegan,connectBudget()))attemptFailed(a,Reason.TIMEOUT,null);
  742                 }
  743                 pruneDynamic();if(recovery!=null)recovery.maintain(now);
  744             }
  745             public void diagnostic(NeighborDiscovery.Issue issue) {
  746                 NeighborManager.this.diagnostic(Reason.valueOf("DISCOVERY_"+issue.name()),null,null,null);
  747             }
  748         });
  749         recovery=new OverlayRecovery(plan.config,instance,clock,UUID::randomUUID,new OverlayRecovery.RecoveryPorts() {
  750             public Map<String,Neighbor.Session> active(){return activeView;}
  751             public List<CandidateCache.CandidateView> candidates(long now){return learner.snapshot();}
  752             public boolean beginRepair(OverlayRecovery.RepairAttempt attempt,ControlMessage.Endpoint endpoint,long left){return startRepair(attempt,endpoint);}
  753             public void cancelRepair(OverlayRecovery.RepairAttempt attempt){cancelRepairAttempt(attempt);}
  754             public void publish(OverlayRecovery.RecoveryStatus status){recoveryView=status;}
  755             public long retryDelay(long base){return nextDelay(base);}
  756         });
  757         learner.start(deadlines);
  758         publish(); started.complete(null);
  759         for (var p : peers.values()) if (initiates(p)) dialPeer(p);
```

## Repair reserve/terminal

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java:767` · SHA-256 `e7ddc13d1e580dbc909e3b7ce2eb34a068a309c7a66156fd911bce7368862bd6`

```text
  767     private boolean startRepair(OverlayRecovery.RepairAttempt repair,ControlMessage.Endpoint endpoint) {
  768         if(phase!=Phase.READY || stopping.get() || draining.get() || !activeView.isEmpty() || !recovery.isCurrent(repair) || io.network().reservations()>=plan.options.maxConnections())return false;
  769         pruneDynamic();var p=peers.get(endpoint.nodeId());
  770         if(p!=null && (!p.dynamic || p.session!=null || p.attempt!=null || p.context!=null))return false;
  771         if(p==null) {
  772             if(peers.values().stream().filter(peer->peer.dynamic).count()>=Math.min(16,plan.options.maxConnections()))return false;
  773             p=new Peer(withInstance(endpoint,ZERO),true);peers.put(endpoint.nodeId(),p);
  774         }
  775         var selected=p;
  776         if(nativeDials.values().stream().anyMatch(a->a.peer==selected))return false;
  777         p.attempt=new Attempt(p,repair);p.state=Neighbor.State.CONNECTING;publish();
  778         emit(new RepairStarted(repair));
  779         resolve(p.attempt,p.configured.host(),p.configured.controlPort());return true;
  780     }
  781     private void cancelRepairAttempt(OverlayRecovery.RepairAttempt repair) {
  782         var p=peers.get(repair.targetId());if(p==null || p.session!=null)return;
  783         var a=p.attempt;
  784         if(a==null || a.repair!=repair)return;
  785         if(a.context!=null && current(a.context))finish(a.context,Reason.STALE,null);
  786         else {retire(a);publish();}
  787     }
  788     private void repairTerminal(Attempt a,Reason reason) {
  789         if(a!=null && a.repair!=null && recovery!=null)recovery.onAttemptTerminal(a.repair,
  790             reason==Reason.TIMEOUT?OverlayRecovery.RecoveryReason.TIMEOUT:reason==Reason.REMOTE_REJECTION?
  791                 OverlayRecovery.RecoveryReason.REJECTED:reason==Reason.RESOURCE_LIMIT?
  792                 OverlayRecovery.RecoveryReason.RESOURCE_LIMIT:OverlayRecovery.RecoveryReason.TRANSPORT);
  793     }
```

## Up/guard/publish order

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java:850` · SHA-256 `e7ddc13d1e580dbc909e3b7ce2eb34a068a309c7a66156fd911bce7368862bd6`

```text
  850     private void activate(Context c) {
  851         if (!current(c) || c.active || !c.written || c.peer == null || c.remoteInstance == null
  852                 || c.direction == Direction.OUTBOUND && !c.acknowledged) return;
  853         if (!c.channel.isOpen() || expired(c.openedAt, budget(c))) { finish(c, Reason.TIMEOUT, null); return; }
  854         var p = c.peer;
  855         if (p.context != c || p.session != null) { finish(c, Reason.CONTEXT, null); return; }
  856         // Admissions can overlap: recheck the shared degree at the serial confirmation point.
  857         // Both configured and repairing sessions must pass this guard before any ACTIVE mutation.
  858         if (activeView.size() >= Math.min(plan.options.maxConnections(), 63)) {
  859             finish(c, Reason.RESOURCE_LIMIT, null); return;
  860         }
  861         if(c.attempt!=null && c.attempt.repair!=null && !recovery.eligible(c.attempt.repair,now())){finish(c,Reason.TIMEOUT,null);return;}
  862         c.active = true; cancel(c.deadline); c.deadline = null;
  863         if (c.attempt != null) { c.attempt.live = false; p.attempt = null; }
  864         p.session = new Neighbor.Session(p.configured.nodeId(), c.remoteInstance, c.channel.id(), c.endpoint);
  865         p.state = Neighbor.State.ACTIVE; p.base = 0; p.delay = 0;
  866         p.selected=3;p.capability=CapabilityState.ACTIVE_DISCOVERY;p.currentReason=Reason.STALE;p.lastConfirmed=null;
  867         learner.up(p.session,c.request);
  868         publish();if(recovery!=null)recovery.onNeighborUp(p.session); emit(new NeighborUp(p.session)); drain(c);
```

## Down/retire order

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java:891` · SHA-256 `e7ddc13d1e580dbc909e3b7ce2eb34a068a309c7a66156fd911bce7368862bd6`

```text
  891     private void finish(Context c, Reason reason, ControlMessage remote) {
  892         if (!current(c)) return;
  893         diagnostic(reason, c.attempt, c, remote);
  894         removeContext(c); c.channel.close();
  895         var p = c.peer;
  896         if (p != null && p.context == c) {
  897             var old = p.session;
  898             if(old!=null&&learner!=null)learner.down(old);
  899             if(reason!=Reason.REQUIRED_DISCOVERY_MISSING&&reason!=Reason.UNSUPPORTED_VERSION&&reason!=Reason.INVALID_HANDSHAKE) {
  900                 p.capability=CapabilityState.TEMPORARILY_UNAVAILABLE;p.currentReason=reason;
  901             }
  902             p.context = null; p.session = null; p.state = stopping.get() ? Neighbor.State.CLOSED : Neighbor.State.DISCONNECTED;
  903             if (c.attempt != null) retire(c.attempt);
  904             publish(); if (old != null) {if(recovery!=null)recovery.onNeighborDown(old);emit(new NeighborDown(old, reason));}
  905             repairTerminal(c.attempt,reason);
  906             if (!stopping.get()) retry(p);
  907         } else if (c.bootstrap && c.attempt != null && live(c.attempt)) {
  908             retire(c.attempt); retryDiscovery();
  909         }
  910     }
  911     private void retire(Attempt a) {
  912         a.live = false; phaseSlotCancel(a);
  913         if (a.job != null) { io.resolver().retire(a.job); a.job = null; }
  914         if (a.peer == null) { if (discovery == a) discovery = null; }
  915         else if (a.peer.attempt == a) { a.peer.attempt = null; a.peer.state = Neighbor.State.DISCONNECTED; }
  916     }
```

## Shutdown existing budget

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java:955` · SHA-256 `e7ddc13d1e580dbc909e3b7ce2eb34a068a309c7a66156fd911bce7368862bd6`

```text
  955     public synchronized void requestClose() {
  956         if (!stopping.compareAndSet(false, true)) return;
  957         closeStarted = draining.get() ? notificationStarted : now();
  958         var services = io; if (services != null) services.requestClose();
  959         var timers = deadlines; if (timers != null) timers.requestClose();
  960         if (owner == null) { started.completeExceptionally(new IllegalStateException("Manager closed")); cleaned.complete(null); publishShutdown(LeaveOutcome.ABORTED); return; }
  961         if (owner.isOwnerThread()) cleanup();
  962         else if (!owner.offer(this::cleanup)) owner.fail(new RejectedExecutionException("Stop could not enter owner"));
  963     }
  964     private void ownerStopped() {
  965         stopping.set(true);
  966         if (closeStarted == 0) closeStarted = draining.get() ? notificationStarted : now();
  967         if (io != null) io.requestClose(); if (deadlines != null) deadlines.requestClose(); cleanup();
  968     }
  969     private void cleanup() {
  970         if (cleanupDone) return; cleanupDone = true;
  971         if (phase != Phase.FAILED) phase = Phase.CLOSED;
  972         if (phase != Phase.FAILED && failure.get() != null) diagnostic(failure.get() instanceof RejectedExecutionException
  973                 ? Reason.RESOURCE_LIMIT : Reason.CONSUMER_FAILURE, null, null, null);
  974         if(recovery!=null)recovery.requestClose(0);
  975         if(learner!=null)learner.close();
  976         cancel(initialSlot); initialSlot = null;
  977         if (discovery != null) retire(discovery);
  978         for (var c : List.copyOf(contexts.values())) finish(c, Reason.SHUTDOWN, null);
  979         for (var p : peers.values()) {
  980             cancel(p.slot); p.slot = null; if (p.attempt != null) retire(p.attempt);
  981             p.state = Neighbor.State.CLOSED; p.session = null;
  982         }
  983         publish();
  984         started.completeExceptionally(new IllegalStateException("Manager closed"));
  985         for (var command : commands) command.completeExceptionally(new IllegalStateException("Manager closed"));
  986         if (registration != null) registration.remove();
  987         cleaned.complete(null); publishShutdown(LeaveOutcome.ABORTED); if (!borrowed) owner.requestClose();
  988     }
  989     public boolean awaitTermination(Duration timeout) {
  990         Objects.requireNonNull(timeout);
  991         if (timeout.isNegative()) throw new IllegalArgumentException("Negative timeout");
  992         if (terminationObserved.get()) return true;
  993         if (owner != null && owner.isOwnerThread()) return cleaned.isDone();
  994         long began = now(), nanos = timeout.toNanos();
  995         try {
  996             if (!cleaned.isDone()) cleaned.get(Math.max(0, remainingNanos(nanos, began)), TimeUnit.NANOSECONDS);
  997         } catch (InterruptedException e) { Thread.currentThread().interrupt(); return false; }
  998         catch (ExecutionException | TimeoutException e) { return false; }
  999         Duration left = remainingMillis(nanos, began);
 1000         if (io != null && (left.isZero() || !io.network().awaitTermination(left))) return false;
 1001         left = remainingMillis(nanos, began);
 1002         if (deadlines != null && (left.isZero() || !deadlines.awaitTermination(left))) return false;
 1003         left = remainingMillis(nanos, began);
 1004         if (io != null && (left.isZero() || !io.awaitTermination(left))) return false;
 1005         left = remainingMillis(nanos, began);
 1006         boolean done = borrowed || owner == null || !left.isZero() && owner.awaitTermination(left);
 1007         if (done) terminationObserved.set(true);
 1008         return done;
 1009     }
 1010     private long remainingNanos(long budget, long began) { return Math.max(0, budget - (now() - began)); }
 1011     private Duration remainingMillis(long budget, long began) { return Duration.ofMillis(TimeUnit.NANOSECONDS.toMillis(remainingNanos(budget, began))); }
 1012     @Override public void close() {
 1013         requestClose(); if (owner != null && owner.isOwnerThread()) return;
 1014         long total = draining.get() ? notificationTotalBudget : plan.config.runtime().control().shutdownTimeout().toNanos();
 1015         long left = remainingNanos(total, closeStarted);
 1016         if (!awaitTermination(Duration.ofNanos(left))) throw new IllegalStateException("Neighbor shutdown deadline: owner, TCP, timers or I/O worker still pending", failure.get());
```

## Real network wrapper

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborManager.java:1278` · SHA-256 `e7ddc13d1e580dbc909e3b7ce2eb34a068a309c7a66156fd911bce7368862bd6`

```text
 1278         public CompletableFuture<Channel> connect(InetSocketAddress remote) {
 1279             var tcp = transport.get();
 1280             if (tcp == null) return CompletableFuture.failedFuture(new IllegalStateException("Network not open"));
 1281             return tcp.connect(remote).thenApply(TcpChannel::new);
 1282         }
 1283         public int reservations() { var tcp = transport.get(); return tcp == null ? 0 : tcp.connectionCount(); }
```

## Time limits

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborDiscovery.java:17` · SHA-256 `1baa9fafadf8765fdd8afb709b184a280f09023f5befb09f6b76d1024bd6cdd9`

```text
   17     static final long TICK = 100_000_000L, QUERY_BUDGET = 2_000_000_000L,
   18             REFRESH = 5_000_000_000L,
   19             GLOBAL_INTERVAL = 250_000_000L, INBOUND_INTERVAL = 1_000_000_000L,
   20             COOLDOWN = 30_000_000_000L;
```

## Host/Query/Peer/Response

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborDiscovery.java:32` · SHA-256 `1baa9fafadf8765fdd8afb709b184a280f09023f5befb09f6b76d1024bd6cdd9`

```text
   32     interface Host
   33     {
   34         boolean post(Runnable task);
   35 
   36         Map<String, Neighbor.Session> active();
   37 
   38         Connection.ExtensionEnqueue enqueue(Neighbor.Session session, ControlMessage message);
   39 
   40         void diagnostic(Issue issue);
   41 
   42         default void recoveryTick(long now)
   43         {
   44         }
   45     }
   46 
   47 
   48 
   49     //* === Classes Internas === *
   50 
   51     private static final class Query
   52     {
   53         final UUID id = UUID.randomUUID();
   54         final long started;
   55 
   56 
   57 
   58         //* === Construtor === *
   59 
   60         Query(long started)
   61         {
   62             this.started = started;
   63         }
   64     }
   65 
   66     private static final class Peer
   67     {
   68         final Neighbor.Session session;
   69         final UUID hello;
   70         final CandidateCache.SourceKey source;
   71 
   72         long generation, watermark, eligibleAt, incomingEligibleAt;
   73         Query query;
   74 
   75 
   76 
   77         //* === Construtor === *
   78 
   79         Peer(Neighbor.Session session, UUID hello, long now)
   80         {
   81             this.session = session;
   82             this.hello = hello;
   83             eligibleAt = incomingEligibleAt = now;
   84             source = new CandidateCache.SourceKey(session.nodeId(), session.instanceId(),
   85                     session.connectionId(), hello);
   86         }
   87     }
   88 
   89     private static final class Response
   90     {
   91         final Peer peer;
   92         final UUID request;
   93         final long observed;
   94 
   95         boolean logical = true;
   96 
   97 
   98 
   99         //* === Construtor === *
  100 
  101         Response(Peer peer, UUID request, long observed)
  102         {
  103             this.peer = peer;
  104             this.request = request;
  105             this.observed = observed;
  106         }
  107     }
```

## Tick/up/down/retire

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborDiscovery.java:152` · SHA-256 `1baa9fafadf8765fdd8afb709b184a280f09023f5befb09f6b76d1024bd6cdd9`

```text
  152     void start(NeighborManager.Deadlines timers)
  153     {
  154         tick = timers.periodic(() ->
  155         {
  156             if(tickPending.compareAndSet(false, true))
  157             {
  158                 if(!host.post(() ->
  159                 {
  160                     tickPending.set(false);
  161 
  162                     if(!closed)
  163                     {
  164                         maintain();
  165                         host.recoveryTick(clock.getAsLong());
  166                     }
  167                 }))
  168                     tickPending.set(false);
  169             }
  170         }, TICK);
  171     }
  172 
  173 
  174 
  175     //* === Event Handling === *
  176 
  177     void up(Neighbor.Session session, UUID hello)
  178     {
  179         if(closed)
  180             return;
  181 
  182         var previous = peers.remove(session.nodeId());
  183 
  184         if(previous != null)
  185             retire(previous);
  186 
  187         if(peers.size() >= 63)
  188             throw new IllegalStateException("Discovery source cap");
  189 
  190         peers.put(session.nodeId(), new Peer(session, hello, clock.getAsLong()));
  191     }
  192 
  193     void down(Neighbor.Session session)
  194     {
  195         var p = peers.get(session.nodeId());
  196 
  197         if(p != null && p.session.equals(session))
  198         {
  199             peers.remove(session.nodeId());
  200             retire(p);
  201         }
  202     }
  203 
  204     private void retire(Peer p)
  205     {
  206         cache.retire(p.source);
  207         p.query = null;
  208 
  209         for(var r : responses)
  210             if(r.peer == p)
  211                 r.logical = false;
  212     }
  213 
  214     private boolean current(Peer p)
  215     {
  216         return !closed && peers.get(p.session.nodeId()) == p;
```

## Identity/current queries/D07e

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborDiscovery.java:225` · SHA-256 `1baa9fafadf8765fdd8afb709b184a280f09023f5befb09f6b76d1024bd6cdd9`

```text
  225     private boolean identity(Peer p, String sender, UUID senderInstance, String recipient,
  226             UUID recipientInstance)
  227     {
  228         return p != null && p.session.nodeId().equals(sender)
  229                 && p.session.instanceId().equals(senderInstance)
  230                 && localId.equals(recipient) && instance.equals(recipientInstance);
  231     }
  232 
  233     boolean receive(Neighbor.Session session, ControlMessage message, long observedAt)
  234     {
  235         var p = peer(session);
  236 
  237         if(!(message.payload() instanceof DiscoveryMessage data)
  238                 || !identity(p, message.senderId(), message.senderInstance(),
  239                         data.recipientId(), data.recipientInstance()))
  240             return false;
  241 
  242         // A prior HELLO token is stale correlation, not an incompatible identity.
  243         // Consume it without touching the current query or either direction's budget.
  244         if(!p.hello.equals(data.helloRequestId()))
  245         {
  246             diagnostic(Issue.STALE);
  247             return true;
  248         }
  249 
  250         if(message.type() == MessageType.DISCOVERY_QUERY && data instanceof DiscoveryMessage.Query)
  251             respond(p, message, observedAt);
  252         else if(message.type() == MessageType.DISCOVERY_SNAPSHOT
  253                 && data instanceof DiscoveryMessage.Snapshot snapshot)
  254             learn(p, message, snapshot);
  255         else
  256             return false;
  257 
  258         return true;
  259     }
  260 
  261     boolean rejected(Neighbor.Session session, MessageCodec.RejectedExtraContent rejection)
  262     {
  263         var p = peer(session);
  264         var e = rejection.envelope();
  265 
  266         if(!identity(p, e.senderId(), e.senderInstance(), e.recipientId(),
  267                 e.recipientInstance()))
  268             return false;
  269 
  270         if(!p.hello.equals(e.helloRequestId()))
  271         {
  272             diagnostic(Issue.STALE);
  273             return true;
  274         }
  275 
  276         diagnostic(Issue.INVALID_CONTENT);
  277 
  278         if(e.type() == MessageType.DISCOVERY_SNAPSHOT && p.query != null
  279                 && p.query.id.equals(e.queryId()))
  280             fail(p, Issue.INVALID_CONTENT);
  281         else if(e.type() == MessageType.DISCOVERY_QUERY)
  282             p.incomingEligibleAt = clock.getAsLong() + COOLDOWN;
  283 
  284         return true;
  285     }
  286 
  287     void error(Neighbor.Session session, ControlMessage message)
  288     {
  289         var p = peer(session);
  290 
  291         if(p == null || !(message.payload() instanceof ControlMessage.ErrorPayload error))
  292             return;
  293 
  294         if(error.relatedType() == 18 && p.query != null
  295                 && p.query.id.equals(message.requestId()))
  296             fail(p, Issue.REMOTE_ERROR);
  297 
  298         if(error.relatedType() == 19)
  299             for(var r : responses)
  300                 if(r.peer == p && r.request.equals(message.requestId()))
  301                 {
  302                     r.logical = false;
  303                     p.incomingEligibleAt = clock.getAsLong() + COOLDOWN;
  304                     diagnostic(Issue.REMOTE_ERROR);
  305                 }
```

## Cache.accept void then watermark update

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborDiscovery.java:308` · SHA-256 `1baa9fafadf8765fdd8afb709b184a280f09023f5befb09f6b76d1024bd6cdd9`

```text
  308     private void learn(Peer p, ControlMessage message, DiscoveryMessage.Snapshot snapshot)
  309     {
  310         long now = clock.getAsLong();
  311         var query = p.query;
  312 
  313         if(query == null || !query.id.equals(message.requestId()))
  314         {
  315             diagnostic(Issue.STALE);
  316             return;
  317         }
  318 
  319         if(snapshot.generation() <= p.watermark)
  320         {
  321             diagnostic(Issue.STALE);
  322             return;
  323         }
  324 
  325         if(now - query.started >= QUERY_BUDGET)
  326         {
  327             fail(p, Issue.TIMEOUT);
  328             return;
  329         }
  330 
  331         try
  332         {
  333             DiscoveryCodec.validateSnapshot(message.senderId(), snapshot.directNeighbors());
  334         }
  335         catch(java.io.IOException | IllegalArgumentException error)
  336         {
  337             fail(p, Issue.INVALID_CONTENT);
  338             return;
  339         }
  340 
  341         cache.accept(p.source, snapshot.generation(), snapshot.directNeighbors(),
  342                 query.started, now);
  343         p.watermark = snapshot.generation();
  344         p.query = null;
  345         p.eligibleAt = now + REFRESH;
```

## Responder independent and bounded

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborDiscovery.java:348` · SHA-256 `1baa9fafadf8765fdd8afb709b184a280f09023f5befb09f6b76d1024bd6cdd9`

```text
  348     private void respond(Peer p, ControlMessage query, long observedAt)
  349     {
  350         long now = clock.getAsLong();
  351 
  352         if(now - observedAt >= QUERY_BUDGET)
  353         {
  354             p.incomingEligibleAt = now + COOLDOWN;
  355             diagnostic(Issue.TIMEOUT);
  356             return;
  357         }
  358 
  359         if(now - p.incomingEligibleAt < 0)
  360         {
  361             diagnostic(Issue.RATE_LIMIT);
  362             return;
  363         }
  364 
  365         p.incomingEligibleAt = now + INBOUND_INTERVAL;
  366 
  367         if(responses.stream().filter(r -> r.logical).count() >= 2 || responses.size() >= 4)
  368         {
  369             p.incomingEligibleAt = now + COOLDOWN;
  370             diagnostic(Issue.BACKPRESSURE);
  371             return;
  372         }
  373 
  374         if(p.generation == Long.MAX_VALUE)
  375         {
  376             p.incomingEligibleAt = now + COOLDOWN;
  377             diagnostic(Issue.GENERATION_EXHAUSTED);
  378             return;
  379         }
  380 
  381         var endpoints = host.active().values().stream().map(Neighbor.Session::endpoint)
  382                 .toList();
  383         var payload = new DiscoveryMessage.Snapshot(p.hello, p.session.nodeId(),
  384                 p.session.instanceId(), p.generation + 1, endpoints);
  385         var response = new Response(p, query.requestId(), observedAt);
  386         var write = host.enqueue(p.session,
  387                 new ControlMessage(MessageType.DISCOVERY_SNAPSHOT, query.requestId(),
  388                         localId, instance, payload));
  389 
  390         if(write.status() != Connection.ExtensionStatus.ACCEPTED)
  391         {
  392             p.incomingEligibleAt = now + COOLDOWN;
  393             diagnostic(Issue.BACKPRESSURE);
  394             return;
  395         }
  396 
  397         p.generation++;
  398         responses.add(response);
  399 
  400         write.written().whenComplete((unused, error) -> host.post(() ->
  401         {
  402             responses.remove(response);
  403 
  404             if(!current(p))
  405                 return;
  406 
  407             if(error != null || clock.getAsLong() - observedAt >= QUERY_BUDGET)
  408             {
  409                 p.incomingEligibleAt = clock.getAsLong() + COOLDOWN;
  410                 diagnostic(error == null ? Issue.TIMEOUT : Issue.WRITE_FAILED);
  411             }
  412         }));
```

## Refresh/failure/global rate and old callbacks

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborDiscovery.java:415` · SHA-256 `1baa9fafadf8765fdd8afb709b184a280f09023f5befb09f6b76d1024bd6cdd9`

```text
  415     private void maintain()
  416     {
  417         long now = clock.getAsLong();
  418         cache.maintenance(now);
  419 
  420         for(var p : peers.values())
  421             if(p.query != null && now - p.query.started >= QUERY_BUDGET)
  422                 fail(p, Issue.TIMEOUT);
  423 
  424         for(var r : responses)
  425             if(r.logical && now - r.observed >= QUERY_BUDGET)
  426             {
  427                 r.logical = false;
  428 
  429                 if(current(r.peer))
  430                     r.peer.incomingEligibleAt = now + COOLDOWN;
  431 
  432                 diagnostic(Issue.TIMEOUT);
  433             }
  434 
  435         if(globalSent && now - globalAt < GLOBAL_INTERVAL
  436                 || peers.values().stream().filter(p -> p.query != null).count() >= 2)
  437             return;
  438 
  439         var eligible = new ArrayList<>(peers.values());
  440         int count = eligible.size();
  441 
  442         for(int i = 0; i < count; i++)
  443         {
  444             int index = (cursor + i) % count;
  445             var p = eligible.get(index);
  446 
  447             if(p.query != null || now - p.eligibleAt < 0)
  448                 continue;
  449 
  450             var query = new Query(now);
  451             p.query = query;
  452             var message = new ControlMessage(MessageType.DISCOVERY_QUERY, query.id,
  453                     localId, instance,
  454                     new DiscoveryMessage.Query(p.hello, p.session.nodeId(),
  455                             p.session.instanceId()));
  456             var write = host.enqueue(p.session, message);
  457             cursor = (index + 1) % count;
  458 
  459             if(write.status() != Connection.ExtensionStatus.ACCEPTED)
  460             {
  461                 fail(p, Issue.BACKPRESSURE);
  462                 return;
  463             }
  464 
  465             globalSent = true;
  466             globalAt = now;
  467 
  468             write.written().whenComplete((unused, error) -> host.post(() ->
  469             {
  470                 if(current(p) && p.query == query && error != null)
  471                     fail(p, Issue.WRITE_FAILED);
  472             }));
  473             return;
  474         }
  475     }
  476 
  477     private void fail(Peer p, Issue issue)
  478     {
  479         p.query = null;
  480         p.eligibleAt = clock.getAsLong() + COOLDOWN;
  481         diagnostic(issue);
```

## Snapshot/close

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/NeighborDiscovery.java:503` · SHA-256 `1baa9fafadf8765fdd8afb709b184a280f09023f5befb09f6b76d1024bd6cdd9`

```text
  503     List<CandidateCache.CandidateView> snapshot()
  504     {
  505         return cache.snapshot(clock.getAsLong());
  506     }
  507 
  508     void close()
  509     {
  510         if(closed)
  511             return;
  512 
  513         closed = true;
  514 
  515         if(tick != null)
  516         {
  517             tick.cancel();
  518             tick = null;
  519         }
  520 
  521         for(var p : peers.values())
  522             retire(p);
  523 
  524         peers.clear();
  525         responses.clear();
  526     }
```

## Cache bounds

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/CandidateCache.java:17` · SHA-256 `c1ef2fc8f888f72e60fadc6ff792498f96f8b8e0c51bb347318c3f82f5d4b3f4`

```text
   17     public static final long TTL_NANOS = 60_000_000_000L;
   18     public static final int MAX_CANDIDATES = 128, MAX_SOURCES = 4;
```

## Proof public records

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/CandidateCache.java:38` · SHA-256 `c1ef2fc8f888f72e60fadc6ff792498f96f8b8e0c51bb347318c3f82f5d4b3f4`

```text
   38     public record SourceKey(String nodeId, UUID instanceId, UUID connectionId, UUID helloRequestId)
   39     {
   40 
   41         //* === Construtor === *
   42 
   43         public SourceKey
   44         {
   45             Objects.requireNonNull(nodeId);
   46             Objects.requireNonNull(instanceId);
   47             Objects.requireNonNull(connectionId);
   48             Objects.requireNonNull(helloRequestId);
   49 
   50             if(!nodeId.matches("[A-Za-z0-9_-]{1,32}")
   51                     || instanceId.equals(new UUID(0, 0)))
   52                 throw new IllegalArgumentException("Source identity");
   53         }
   54     }
   55 
   56     public record CandidateEndpoint(String nodeId, String host, int controlPort, int dataPort,
   57             NodeRole role)
   58     {
   59 
   60         //* === Construtor === *
   61 
   62         public CandidateEndpoint
   63         {
   64             host = DiscoveryCodec.normalizeHost(host);
   65             Objects.requireNonNull(nodeId);
   66             Objects.requireNonNull(role);
   67         }
   68     }
   69 
   70     public record Provenance(SourceKey source, long generation, CandidateEndpoint advertised,
   71             UUID observedInstance,
   72             long queryStartedNanos, long learnedNanos, long ttlNanos)
   73     {
   74     }
   75 
   76     public record CandidateView(String nodeId, CandidateState state,
   77             Optional<CandidateEndpoint> endpoint,
   78             List<Provenance> sources)
   79     {
   80 
   81         //* === Construtor === *
   82 
   83         public CandidateView
   84         {
   85             Objects.requireNonNull(nodeId);
   86             Objects.requireNonNull(state);
   87             Objects.requireNonNull(endpoint);
   88             sources = List.copyOf(sources);
```

## Void admission/source validation

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/CandidateCache.java:167` · SHA-256 `c1ef2fc8f888f72e60fadc6ff792498f96f8b8e0c51bb347318c3f82f5d4b3f4`

```text
  167     public void accept(SourceKey source, long generation, List<ControlMessage.Endpoint> entries,
  168             long queryStarted, long now)
  169     {
  170         Objects.requireNonNull(source);
  171 
  172         try
  173         {
  174             DiscoveryCodec.validateSnapshot(source.nodeId(), entries);
  175         }
  176         catch(IOException | IllegalArgumentException | NullPointerException error)
  177         {
  178             diagnostic.accept(Rejection.INVALID);
  179             return;
  180         }
  181 
  182         expire(now);
  183 
  184         if(generation <= 0 || now - queryStarted < 0
  185                 || now - queryStarted >= TTL_NANOS)
  186         {
  187             diagnostic.accept(Rejection.STALE);
  188             return;
  189         }
  190 
  191         for(var claims : candidates.values())
  192         {
  193             var previous = claims.get(source);
  194 
  195             if(previous != null && (previous.retired || previous.proof.generation() >= generation))
  196             {
  197                 diagnostic.accept(Rejection.STALE);
  198                 return;
  199             }
```

## Per-entry filters and retire/expiry

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/CandidateCache.java:202` · SHA-256 `c1ef2fc8f888f72e60fadc6ff792498f96f8b8e0c51bb347318c3f82f5d4b3f4`

```text
  202         for(var e : entries)
  203         {
  204             if(e.nodeId().equals(localId))
  205             {
  206                 diagnostic.accept(Rejection.SELF);
  207                 continue;
  208             }
  209 
  210             if(configured.containsKey(e.nodeId()))
  211             {
  212                 diagnostic.accept(Rejection.CONFIGURED);
  213                 continue;
  214             }
  215 
  216             if(protectedTcp.contains(tcp(e.host(), e.controlPort()))
  217                     || protectedUdp.contains(tcp(e.host(), e.dataPort())))
  218             {
  219                 diagnostic.accept(Rejection.CONFLICT);
  220                 continue;
  221             }
  222 
  223             var claims = candidates.get(e.nodeId());
  224 
  225             if(claims == null)
  226             {
  227                 if(candidates.size() >= MAX_CANDIDATES)
  228                 {
  229                     diagnostic.accept(Rejection.CAPACITY);
  230                     continue;
  231                 }
  232 
  233                 claims = new LinkedHashMap<>();
  234                 candidates.put(e.nodeId(), claims);
  235             }
  236 
  237             if(!claims.containsKey(source) && claims.size() >= MAX_SOURCES)
  238             {
  239                 diagnostic.accept(Rejection.CAPACITY);
  240                 continue;
  241             }
  242 
  243             claims.put(source,
  244                     new Claim(new Provenance(source, generation, endpoint(e), e.instanceId(),
  245                             queryStarted, now, TTL_NANOS)));
  246         }
  247     }
  248 
  249     public void retire(SourceKey source)
  250     {
  251         for(var claims : candidates.values())
  252         {
  253             var claim = claims.get(source);
  254 
  255             if(claim != null)
  256                 claim.retired = true;
  257         }
  258     }
  259 
  260     private void expire(long now)
  261     {
  262         var nodes = candidates.values().iterator();
  263 
  264         while(nodes.hasNext())
  265         {
  266             var claims = nodes.next().values().iterator();
  267 
  268             while(claims.hasNext())
  269             {
  270                 var proof = claims.next().proof;
  271 
  272                 if(now - proof.queryStartedNanos() >= proof.ttlNanos())
  273                 {
  274                     claims.remove();
  275                     diagnostic.accept(Rejection.EXPIRED);
  276                 }
  277             }
  278         }
  279 
  280         candidates.values().removeIf(Map::isEmpty);
```

## Immutable selected proof

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/OverlayRecovery.java:53` · SHA-256 `939264431aa6a738c0a69734b6037f3eb5fe4fd6fdfd344a19bd34f8e608d9aa`

```text
   53     public record RepairAttempt(UUID requestId, UUID instanceId, long needEpoch,
   54             CandidateCache.SourceKey source,
   55             String targetId, long generation, long queryStartedNanos, long ttlNanos,
   56             long selectedAtNanos)
   57     {
   58 
   59         //* === Construtor === *
   60 
   61         public RepairAttempt
   62         {
   63             Objects.requireNonNull(requestId);
   64             Objects.requireNonNull(instanceId);
   65             Objects.requireNonNull(source);
   66             Objects.requireNonNull(targetId);
   67         }
```

## Original TTL eligibility and terminal

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/OverlayRecovery.java:148` · SHA-256 `939264431aa6a738c0a69734b6037f3eb5fe4fd6fdfd344a19bd34f8e608d9aa`

```text
  148     boolean isCurrent(RepairAttempt attempt)
  149     {
  150         return !closed && current == attempt;
  151     }
  152 
  153     private boolean expired(RepairAttempt a, long now)
  154     {
  155         return now - a.selectedAtNanos() >= TOTAL_BUDGET
  156                 || now - a.queryStartedNanos() < 0
  157                 || now - a.queryStartedNanos() >= a.ttlNanos();
  158     }
  159 
  160     boolean eligible(RepairAttempt attempt, long now)
  161     {
  162         if(!isCurrent(attempt) || !ports.active().isEmpty() || expired(attempt, now))
  163             return false;
  164 
  165         return ports.candidates(now).stream().anyMatch(c -> c.nodeId().equals(attempt.targetId())
  166                 && c.state() == CandidateCache.CandidateState.AVAILABLE
  167                 && c.endpoint().filter(selectedEndpoint::equals).isPresent());
  168     }
  169 
  170     void onAttemptTerminal(RepairAttempt attempt, RecoveryReason reason)
  171     {
  172         if(!isCurrent(attempt))
  173             return;
  174 
  175         current = null;
  176         selectedEndpoint = null;
  177 
  178         long max = configuration.runtime().overlay().retryMax().toMillis();
  179         var previous = retries.get(attempt.targetId());
  180 
  181         long base = previous == null
  182                 ? configuration.runtime().overlay().retryInitial().toMillis()
  183                 : previous.baseMillis() > max / 2 ? max
  184                         : Math.min(max, previous.baseMillis() * 2);
  185         long delay = Math.max(1, Math.min(max, ports.retryDelay(base)));
  186 
  187         retries.put(attempt.targetId(), new Retry(clock.getAsLong(), base, delay));
  188         publish(Phase.ISOLATED, reason, Optional.of(attempt.targetId()), delay);
  189     }
```

## Same-owner maintenance cancellation

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/OverlayRecovery.java:195` · SHA-256 `939264431aa6a738c0a69734b6037f3eb5fe4fd6fdfd344a19bd34f8e608d9aa`

```text
  195     void maintain(long now)
  196     {
  197         if(closed)
  198             return;
  199 
  200         if(!ports.active().isEmpty())
  201         {
  202             var old = current;
  203             current = null;
  204             selectedEndpoint = null;
  205             isolated = false;
  206 
  207             if(old != null)
  208                 ports.cancelRepair(old);
  209 
  210             publish(Phase.ACTIVE, RecoveryReason.SATISFIED, Optional.empty(), 0);
  211             return;
  212         }
  213 
  214         if(!isolated)
  215         {
  216             if(epoch == Long.MAX_VALUE)
  217             {
  218                 publish(Phase.ISOLATED, RecoveryReason.EXHAUSTED, Optional.empty(), 0);
  219                 return;
  220             }
  221 
  222             epoch++;
  223             isolated = true;
  224         }
  225 
  226         if(current != null)
  227         {
  228             if(eligible(current, now))
  229                 return;
  230 
  231             var old = current;
  232             var reason = now - old.selectedAtNanos() >= TOTAL_BUDGET ? RecoveryReason.TIMEOUT
  233                     : expired(old, now) ? RecoveryReason.EXPIRED : RecoveryReason.CONFLICT;
  234 
  235             onAttemptTerminal(old, reason);
  236             ports.cancelRepair(old);
  237             return;
```

## Proof selection/remaining budget

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/OverlayRecovery.java:280` · SHA-256 `939264431aa6a738c0a69734b6037f3eb5fe4fd6fdfd344a19bd34f8e608d9aa`

```text
  280             var proof = c.sources().stream()
  281                     .filter(p -> p.ttlNanos() > 0 && now - p.queryStartedNanos() >= 0
  282                             && now - p.queryStartedNanos() < p.ttlNanos())
  283                     .sorted(Comparator.comparing((CandidateCache.Provenance p) -> p.source().nodeId())
  284                             .thenComparing(p -> p.source().connectionId().toString()))
  285                     .findFirst();
  286 
  287             if(proof.isEmpty())
  288                 continue;
  289 
  290             var id = Objects.requireNonNull(ids.get());
  291 
  292             if(id.equals(new UUID(0, 0)))
  293             {
  294                 publish(Phase.ISOLATED, RecoveryReason.EXHAUSTED, Optional.empty(), 0);
  295                 return;
  296             }
  297 
  298             var p = proof.get();
  299             selectedEndpoint = c.endpoint().orElseThrow();
  300 
  301             current = new RepairAttempt(id, instance, epoch, p.source(), c.nodeId(),
  302                     p.generation(), p.queryStartedNanos(), p.ttlNanos(), now);
  303 
  304             var endpoint = new ControlMessage.Endpoint(c.nodeId(), new UUID(0, 0),
  305                     selectedEndpoint.host(), selectedEndpoint.controlPort(),
  306                     selectedEndpoint.dataPort(), selectedEndpoint.role());
  307 
  308             cursor = (index + 1) % size;
  309             publish(Phase.REQUESTING, RecoveryReason.CONNECTING, Optional.of(c.nodeId()), 0);
  310 
  311             var attempt = current;
  312             long remaining = Math.min(TOTAL_BUDGET,
  313                     p.ttlNanos() - (now - p.queryStartedNanos()));
  314 
  315             if(!ports.beginRepair(attempt, endpoint, remaining))
  316                 onAttemptTerminal(attempt, RecoveryReason.RESOURCE_LIMIT);
```

## Extra physical admission

`Projeto/src/main/java/pt/uminho/esr/ott/transport/Connection.java:305` · SHA-256 `b211c185ba50636eacfbcfd1c2024c21507b0f8c3db385267d6fed2c72b61c59`

```text
  305     /** Nonclosing admission, common FIFO; acquire the node's physical quota before encoding. */
  306     public ExtensionEnqueue trySendExtension(ControlMessage message)
  307     {
  308         if(message == null || (message.type() != MessageType.DISCOVERY_QUERY && message.type() != MessageType.DISCOVERY_SNAPSHOT))
  309             return refused(ExtensionStatus.INVALID_MESSAGE);
  310 
  311         if(!isOpen())
  312             return refused(ExtensionStatus.CLOSED);
  313 
  314         if(!owner.acquireExtraWrite())
  315             return refused(ExtensionStatus.BACKPRESSURED);
  316 
  317         boolean admitted = false;
  318 
  319         try
  320         {
  321             byte[] frame;
  322 
  323             try
  324             {
  325                 frame = MessageCodec.encode(message);
  326             }
  327             catch(IOException | IllegalArgumentException | NullPointerException error)
  328             {
  329                 return refused(ExtensionStatus.INVALID_MESSAGE);
  330             }
  331 
  332             var confirmation = new CompletableFuture<Void>();
  333             var entry = new PendingWrite(frame, confirmation, true);
  334 
  335             synchronized(this)
  336             {
  337                 if(!isOpen())
  338                     return refused(ExtensionStatus.CLOSED);
  339 
  340                 if(output.remainingCapacity() < 2 || queuedExtra != 0)
  341                     return refused(ExtensionStatus.BACKPRESSURED);
  342 
  343                 if(!output.offer(entry))
  344                     throw new IllegalStateException("FIFO admission changed under producer monitor");
  345 
  346                 queuedExtra++;
  347                 confirmations.add(entry);
  348                 admitted = true;
  349             }
  350 
  351             return new ExtensionEnqueue(ExtensionStatus.ACCEPTED, confirmation.minimalCompletionStage());
  352         }
  353         finally
  354         {
  355             if(!admitted)
  356                 owner.releaseExtraWrite();
  357         }
  358     }
  359 
  360     private void releaseExtra(PendingWrite entry)
  361     {
  362         if(entry.extra && !entry.released)
  363         {
  364             entry.released = true;
  365             owner.releaseExtraWrite();
```

## Physical release after write/terminal

`Projeto/src/main/java/pt/uminho/esr/ott/transport/Connection.java:450` · SHA-256 `b211c185ba50636eacfbcfd1c2024c21507b0f8c3db385267d6fed2c72b61c59`

```text
  450                 PendingWrite entry = output.take();
  451                 destination.dequeued();
  452 
  453                 synchronized(this)
  454                 {
  455                     if(!isOpen())
  456                         break;
  457 
  458                     inFlight = entry;
  459 
  460                     if(entry.extraQueued)
  461                     {
  462                         entry.extraQueued = false;
  463                         queuedExtra--;
  464                     }
  465                 }
  466 
  467                 destination.write(entry.frame);
  468                 destination.flush();
  469 
  470                 synchronized(this)
  471                 {
  472                     if(!entry.decided)
  473                     {
  474                         entry.decided = true;
  475                         if(!isOpen())
  476                             entry.failure = closedError();
  477                     }
  478 
  479                     confirmations.remove(entry);
  480                     releaseExtra(entry);
  481                     inFlight = null;
  482                 }
  483 
  484                 entry.publish();
  485             }
  486         }
  487         catch(InterruptedException e)
  488         {
  489             Thread.currentThread().interrupt();
  490         }
  491         catch(IOException e)
  492         {
  493             close(CloseReason.IO_ERROR);
  494         }
  495         finally
  496         {
  497             close(CloseReason.IO_ERROR);
  498 
  499             final ArrayList<PendingWrite> pending;
  500 
  501             synchronized(this)
  502             {
  503                 pending = new ArrayList<>(confirmations);
  504                 confirmations.clear();
  505 
  506                 for(var entry : pending)
  507                     releaseExtra(entry);
  508 
  509                 queuedExtra = 0;
  510                 inFlight = null;
  511             }
  512 
  513             // Close has decided failure. User continuations run only here, outside both locks.
  514             try
  515             {
  516                 for(var entry : pending)
  517                     entry.publish();
  518             }
  519             finally
  520             {
  521                 workerFinished();
```

## Global4 tickets

`Projeto/src/main/java/pt/uminho/esr/ott/transport/Transport.java:94` · SHA-256 `83203e89b0d20f7bb1968023aae3f29d1af222a33320e4a969af6c54323747eb`

```text
   94     private final AtomicInteger extraWrites = new AtomicInteger();
   95 
   96 
   97 
   98     //* === Métodos de Controlo de Escrita Extra === *
   99 
  100     boolean acquireExtraWrite()
  101     {
  102         int used;
  103 
  104         do
  105         {
  106             used = extraWrites.get();
  107             if(used >= 4)
  108                 return false;
  109         }
  110         while(!extraWrites.compareAndSet(used, used + 1));
  111 
  112         return true;
  113     }
  114 
  115     void releaseExtraWrite()
  116     {
  117         if(extraWrites.decrementAndGet() < 0)
  118             throw new IllegalStateException("Extra ledger underflow");
  119     }
  120 
  121     public int extraWritesInProgress()
  122     {
  123         return extraWrites.get();
```

## Physical dial reservation

`Projeto/src/main/java/pt/uminho/esr/ott/transport/Transport.java:175` · SHA-256 `83203e89b0d20f7bb1968023aae3f29d1af222a33320e4a969af6c54323747eb`

```text
  175     /** Includes pending outbound dials and connections whose I/O is still terminating. */
  176     public int connectionCount()
  177     {
  178         synchronized(lifecycle)
  179         {
  180             return sockets.size();
  181         }
  182     }
  183 
  184     /** No DNS resolution here: resolve endpoints off the node's serial control thread. */
  185     public CompletableFuture<Connection> connect(InetSocketAddress remote)
  186     {
  187         requireResolved(remote);
  188         var result = new CompletableFuture<Connection>();
  189         var socket = new Socket();
  190 
  191         synchronized(lifecycle)
  192         {
  193             if(!reserve(socket))
  194             {
  195                 closeSocket(socket);
  196                 return CompletableFuture.failedFuture(new IOException(closed ? "Transport closed" : "Connection limit"));
  197             }
  198 
  199             launch("dial", () ->
  200             {
  201                 try
  202                 {
  203                     socket.connect(remote, (int) options.connectTimeout().toMillis());
  204                     Connection connection = attach(socket);
  205                     if(!result.complete(connection))
  206                         connection.close();
  207                 }
  208                 catch(IOException | RuntimeException e)
  209                 {
  210                     closeSocket(socket);
  211                     release(socket);
  212                     result.completeExceptionally(e);
  213                 }
  214             });
  215         }
  216 
  217         result.whenComplete((connection, error) ->
  218         {
  219             if(result.isCancelled())
  220                 closeSocket(socket);
  221         });
  222 
  223         return result;
```

## Forward arbitrary Event

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/OverlayNode.java:280` · SHA-256 `120b2984d4b7a62521728bd54f365e09bffe0aefcd864db5d2ac5e0d759ee716`

```text
  280     private void onNeighborEvent(NeighborManager.Event event)
  281     {
  282         try
  283         {
  284             if(event instanceof NeighborManager.Diagnostic d && (d.phase() == NeighborManager.Phase.FAILED
  285                     || d.phase() == NeighborManager.Phase.CLOSED && (d.reason() == NeighborManager.Reason.RESOURCE_LIMIT
  286                     || d.reason() == NeighborManager.Reason.CONSUMER_FAILURE)))
  287                 failure.compareAndSet(null, new IllegalStateException("Neighbor service: " + d.reason()));
  288 
  289             try
  290             {
  291                 var m = monitor;
  292                 if(m != null)
  293                     m.onEvent(event);
  294             }
  295             finally
  296             {
  297                 var r = routing;
  298                 if(r != null)
  299                     r.onNeighborEvent(event);
  300             }
  301         }
  302         catch(RuntimeException e)
  303         {
  304             failMonitoring(e);
  305         }
  306         finally
  307         {
  308             observer.onEvent(event);
  309         }
```

## Public candidate/recovery projections

`Projeto/src/main/java/pt/uminho/esr/ott/overlay/OverlayNode.java:474` · SHA-256 `120b2984d4b7a62521728bd54f365e09bffe0aefcd864db5d2ac5e0d759ee716`

```text
  474     public CompletionStage<java.util.List<CandidateCache.CandidateView>> candidates()
  475     {
  476         var m = manager;
  477         return m == null ? CompletableFuture.completedStage(java.util.List.of()) : m.candidates();
  478     }
  479 
  480     public OverlayRecovery.RecoveryStatus recoveryStatus()
  481     {
  482         var m = manager;
  483         return m == null ?
  484                 new OverlayRecovery.RecoveryStatus(OverlayRecovery.Phase.WAITING, OverlayRecovery.RecoveryReason.NONE, 0, Optional.empty(), 0)
```

## Actual CLI commands

`Projeto/src/main/java/pt/uminho/esr/ott/app/OttApplication.java:255` · SHA-256 `2cfcf610d6c09a7ea211fb2c01d821c88362d1ef2122b8a98002763208ea0a05`

```text
  255         try
  256         {
  257             invocation = parse(arguments);
  258 
  259             if(invocation.help())
  260             {
  261                 output.println("Usage: --role BOOTSTRAP|SERVER|RELAY|CLIENT --config <file>; commands: neighbors, recovery, routes, catalog, metrics, trace UUID, quit");
  262                 return new ExecutionResult(0, true, true, true);
  263             }
```

## Existing generic event output

`Projeto/src/main/java/pt/uminho/esr/ott/app/OttApplication.java:1133` · SHA-256 `2cfcf610d6c09a7ea211fb2c01d821c88362d1ef2122b8a98002763208ea0a05`

```text
 1133             UUID instance, AtomicReference<OverlayNode> reference)
 1134     {
 1135         return event ->
 1136         {
 1137             console.log("EVENT node=" + config.nodeId() + " instance=" + instance + " " + event,
 1138                     event instanceof NeighborManager.Received r && r.message().type() == pt.uminho.esr.ott.protocol.MessageType.ERROR);
 1139 
 1140             if(event instanceof NeighborManager.Received received)
 1141             {
```

## Controlled clock/host/physical writes

`Projeto/src/test/java/pt/uminho/esr/ott/overlay/NeighborDiscoveryTest.java:39` · SHA-256 `edf496011b5fb08d1f8aaa165d3f3255f5b6965f0e26e7492c7c1bee6a4dfd45`

```text
   39     record Sent(Neighbor.Session peer,ControlMessage message,CompletableFuture<Void> physical) { }
   40     static final class Learning implements NeighborDiscovery.Host,AutoCloseable {
   41         final AtomicLong clock=new AtomicLong(1000);
   42         final NeighborManagerTest.FakeTimers timers=new NeighborManagerTest.FakeTimers(clock);
   43         final Map<String,ControlMessage.Endpoint> configured=new LinkedHashMap<>();
   44         final Map<String,Neighbor.Session> active=new LinkedHashMap<>();
   45         final Map<String,UUID> hello=new HashMap<>();
   46         final ArrayDeque<Runnable> owner=new ArrayDeque<>();
   47         final List<Sent> writes=new ArrayList<>();final List<NeighborDiscovery.Issue> issues=new ArrayList<>();
   48         final UUID instance=UUID.randomUUID();final NeighborDiscovery service;
   49         boolean hold,backpressure,closed;int physical,peak;
   50         Learning(String... ids) {
   51             int port=5000;
   52             for(String id:ids){configured.put(id,new ControlMessage.Endpoint(id,new UUID(0,0),"127.0.0.1",port,port+1,NodeRole.RELAY));port+=10;}
   53             timers.limit(128);service=new NeighborDiscovery(CandidateCacheTest.config(),instance,configured,clock::get,this);service.start(timers);
   54             for(String id:ids)up(id);
   55         }
   56         Neighbor.Session up(String id) {
   57             var ep=configured.get(id);var remote=UUID.randomUUID();
   58             var session=new Neighbor.Session(id,remote,UUID.randomUUID(),new ControlMessage.Endpoint(id,remote,ep.host(),ep.controlPort(),ep.dataPort(),ep.role()));
   59             active.put(id,session);hello.put(id,UUID.randomUUID());service.up(session,hello.get(id));return session;
   60         }
   61         void down(String id){service.down(active.remove(id));}
   62         public boolean post(Runnable task){if(closed)return false;owner.add(task);return true;}
   63         public Map<String,Neighbor.Session> active(){return Map.copyOf(active);}
   64         public Connection.ExtensionEnqueue enqueue(Neighbor.Session session,ControlMessage message) {
   65             if(backpressure||physical>=4)return Connection.refused(Connection.ExtensionStatus.BACKPRESSURED);
   66             try{MessageCodec.encode(message);}catch(Exception error){throw new AssertionError(error);}
   67             physical++;peak=Math.max(peak,physical);var written=new CompletableFuture<Void>();
   68             written.whenComplete((v,e)->physical--);writes.add(new Sent(session,message,written));
   69             if(!hold)written.complete(null);
   70             return new Connection.ExtensionEnqueue(Connection.ExtensionStatus.ACCEPTED,written.minimalCompletionStage());
   71         }
   72         public void diagnostic(NeighborDiscovery.Issue issue){issues.add(issue);}
   73         void pump(){int events=0;while(!owner.isEmpty()){assertTrue(++events<1000);owner.remove().run();}}
   74         void advance(long nanos){timers.advance(nanos);pump();}
   75         Sent query(){advance(NeighborDiscovery.TICK);return writes.stream().filter(w->w.message.type()==MessageType.DISCOVERY_QUERY).reduce((a,b)->b).orElseThrow();}
   76         ControlMessage reply(Sent query,long generation,List<ControlMessage.Endpoint> entries){return new ControlMessage(MessageType.DISCOVERY_SNAPSHOT,query.message.requestId(),query.peer.nodeId(),query.peer.instanceId(),new DiscoveryMessage.Snapshot(hello.get(query.peer.nodeId()),"C",instance,generation,entries));}
   77         void learn(Sent query,long generation,List<ControlMessage.Endpoint> entries){assertTrue(service.receive(query.peer,reply(query,generation,entries),clock.get()));pump();}
   78         ControlMessage request(String id){var peer=active.get(id);return new ControlMessage(MessageType.DISCOVERY_QUERY,UUID.randomUUID(),id,peer.instanceId(),new DiscoveryMessage.Query(hello.get(id),"C",instance));}
   79         public void close(){service.close();closed=true;for(var w:writes)w.physical.completeExceptionally(new IllegalStateException("test writer stopped"));owner.clear();timers.requestClose();assertEquals(0,physical);}
```

## Old early/reciprocal learning expectations

`Projeto/src/test/java/pt/uminho/esr/ott/overlay/NeighborDiscoveryTest.java:224` · SHA-256 `edf496011b5fb08d1f8aaa165d3f3255f5b6965f0e26e7492c7c1bee6a4dfd45`

```text
  224     @Test @org.junit.jupiter.api.Timeout(20) void D03D05_realTcpLearnsSAndCWithoutBootstrapAndRetainsAfterRelayLoss()throws Exception {
  225         try(var g=new Graph(false)) {
  226             g.start();g.bootstrap.close();NeighborManagerTest.until(()->g.learned("C","S")&&g.learned("S","C"));
  227             var before=g.candidates("C");assertTrue(before.stream().flatMap(v->v.sources().stream()).allMatch(p->Set.of("R1","R2").contains(p.source().nodeId())));
  228             g.lose("R1");g.lose("R2");NeighborManagerTest.until(()->g.nodes.get("C").snapshot().keySet().stream().noneMatch(Set.of("R1","R2")::contains)&&g.nodes.get("S").snapshot().keySet().stream().noneMatch(Set.of("R1","R2")::contains));
  229             assertTrue(g.learned("C","S"));assertTrue(g.learned("S","C"));assertFalse(g.nodes.get("C").start().toCompletableFuture().isCompletedExceptionally());
  230             // The application now repairs; the isolated Discovery service still never dials (D09).
  231             assertTrue(g.candidates("C").stream().anyMatch(c->c.nodeId().equals("S")));
  232         }
  233     }
  234     @Test @org.junit.jupiter.api.Timeout(20) void D04_realTcpLearnsR1AndRetainsHealthySR1SessionAfterR2R3Loss()throws Exception {
  235         try(var g=new Graph(true)) {
  236             g.start();var surviving=g.nodes.get("S").snapshot().get("R1");g.bootstrap.close();
  237             NeighborManagerTest.until(()->g.learned("C","R1")&&g.learned("R1","C"));g.lose("R2");g.lose("R3");
  238             NeighborManagerTest.until(()->!g.nodes.get("C").snapshot().containsKey("R2")&&!g.nodes.get("C").snapshot().containsKey("R3")&&g.nodes.get("R1").snapshot().containsKey("S"));
  239             assertEquals(surviving,g.nodes.get("S").snapshot().get("R1"));assertTrue(g.learned("C","R1"));assertTrue(g.learned("R1","C"));
  240             // Exact new-edge establishment is covered by OverlayRecoveryTest.D04; retain the learning oracle here.
  241             assertTrue(g.learned("C","R1"));
```

## Existing immutable original proof oracles

`Projeto/src/test/java/pt/uminho/esr/ott/overlay/OverlayRecoveryTest.java:138` · SHA-256 `e366b283c10969f8742d7d17e55ee439953c934f68e94e3f7d9cd88c9d111d25`

```text
  138     @Test void D15_originalClaimDeadlineDoesNotExtendAfterCacheRefresh() {
  139         var p=new Policy();p.candidates.add(p.candidate("A",-59_000_000_000L));p.tick(0);assertEquals(1,p.launched.size());
  140         p.tick(500_000_000L);p.candidates.set(0,p.candidate("A",p.clock.get()));p.tick(500_000_000L);
  141         assertEquals(1,p.cancelled.size());assertEquals(OverlayRecovery.RecoveryReason.EXPIRED,p.service.snapshot().reason());
  142     }
  143     @Test void D15_totalBudgetAndOldCallbackCannotCancelFreshAttempt() {
  144         var p=new Policy();p.candidates.add(p.candidate("A",0));p.tick(0);var old=p.launched.getFirst();
  145         p.tick(OverlayRecovery.TOTAL_BUDGET);assertEquals(1,p.cancelled.size());assertEquals(OverlayRecovery.RecoveryReason.TIMEOUT,p.service.snapshot().reason());
  146         p.tick(500_000_000L);var fresh=p.launched.getLast();assertNotSame(old,fresh);p.service.onAttemptTerminal(old,OverlayRecovery.RecoveryReason.TRANSPORT);
  147         assertTrue(p.service.isCurrent(fresh));
```

## Old TCP learning preconditions

`Projeto/src/test/java/pt/uminho/esr/ott/overlay/OverlayRecoveryTest.java:161` · SHA-256 `e366b283c10969f8742d7d17e55ee439953c934f68e94e3f7d9cd88c9d111d25`

```text
  161     @Test @org.junit.jupiter.api.Timeout(20) void D03_realTcpLearnsBeforeFailureAndFormsSCOnSameSurvivors()throws Exception {
  162         try(var g=new NeighborDiscoveryTest.Graph(false)) {
  163             g.start();g.bootstrap.close();until(()->g.learned("C","S")&&g.learned("S","C"));
  164             g.lose("R1");until(()->g.nodes.get("C").snapshot().keySet().equals(Set.of("R2"))&&g.nodes.get("S").snapshot().keySet().equals(Set.of("R2")));
  165             assertFalse(g.nodes.get("C").snapshot().containsKey("S"));g.lose("R2");
  166             until(()->g.nodes.get("C").snapshot().keySet().equals(Set.of("S"))&&g.nodes.get("S").snapshot().keySet().equals(Set.of("C")));
  167             assertFalse(g.nodes.get("C").start().toCompletableFuture().isCompletedExceptionally());assertFalse(g.nodes.get("S").start().toCompletableFuture().isCompletedExceptionally());
  168         }
  169     }
  170     @Test @org.junit.jupiter.api.Timeout(20) void D04_realTcpFormsR1CAndPreservesHealthySR1()throws Exception {
  171         try(var g=new NeighborDiscoveryTest.Graph(true)) {
  172             g.start();g.bootstrap.close();var healthy=g.nodes.get("S").snapshot().get("R1");
  173             until(()->g.learned("C","R1")&&g.learned("R1","C"));g.lose("R2");
  174             until(()->g.nodes.get("C").snapshot().keySet().equals(Set.of("R3")));assertFalse(g.nodes.get("C").snapshot().containsKey("R1"));
  175             g.lose("R3");until(()->g.nodes.get("C").snapshot().keySet().equals(Set.of("R1"))&&g.nodes.get("R1").snapshot().keySet().equals(Set.of("S","C")));
  176             assertEquals(healthy,g.nodes.get("S").snapshot().get("R1"));
```

## Controlled DNS future and dial counter

`Projeto/src/test/java/pt/uminho/esr/ott/overlay/NeighborManagerTest.java:120` · SHA-256 `472944d87f790fb3305361bc5bd78321519bab825da7563ade400ef13c2111e2`

```text
  120     static final class FakeIo implements NeighborManager.IoServices, NeighborManager.Resolver, NeighborManager.Network {
  121         record Dial(InetSocketAddress remote, CompletableFuture<NeighborManager.Channel> future) {}
  122         final List<Dial> dials = new ArrayList<>();
  123         final List<String> resolved = new ArrayList<>();
  124         final Map<UUID, CompletableFuture<InetAddress>> jobs = new LinkedHashMap<>();
  125         final List<UUID> retired = new ArrayList<>();
  126         NeighborManager.Sink sink; Transport.Options options;
  127         boolean stopped, holdDns, holdBind, holdTermination; CompletableFuture<InetSocketAddress> binding;
  128         AtomicLong awaitClock; long consumeMillis; final List<Duration> awaitBudgets = new ArrayList<>();
  129         public NeighborManager.Resolver resolver() { return this; }
  130         public NeighborManager.Network network() { return this; }
  131         public CompletableFuture<InetAddress> resolve(UUID id, String host) {
  132             resolved.add(host); var f = new CompletableFuture<InetAddress>(); jobs.put(id, f);
  133             if (!holdDns) f.complete(InetAddress.getLoopbackAddress()); return f;
  134         }
  135         public void retire(UUID id) { retired.add(id); }
  136         public CompletableFuture<InetSocketAddress> open(InetSocketAddress address, Transport.Options options, NeighborManager.Sink sink) {
  137             this.options = options; this.sink = sink; binding = new CompletableFuture<>();
  138             if (!holdBind) binding.complete(address); return binding;
  139         }
  140         public CompletableFuture<NeighborManager.Channel> connect(InetSocketAddress address) {
  141             var f = new CompletableFuture<NeighborManager.Channel>(); dials.add(new Dial(address, f)); return f;
  142         }
  143         public int reservations() { return dials.size(); }
```

## D07e current-query controls

`Projeto/src/test/java/pt/uminho/esr/ott/overlay/NeighborManagerTest.java:863` · SHA-256 `472944d87f790fb3305361bc5bd78321519bab825da7563ade400ef13c2111e2`

```text
  863     @Test void D07eOldHelloTokenOnCurrentConnectionPreservesQueryAndClaims() {
  864         for(String kind:List.of("snapshot","query","rejected-snapshot","rejected-query"))try(var f=new Fixture("A")) {
  865             f.ready("B");var channel=f.outbound(true);var remote=UUID.randomUUID();f.ok(channel,remote);
  866             var session=f.manager.snapshot().get("B");f.timers.advance(NeighborDiscovery.TICK);f.pump();
  867             var first=channel.extraWrites.getLast();var hello=((DiscoveryMessage.Query)first.payload()).helloRequestId();
  868             var candidate=endpoint("S",UUID.randomUUID(),18000);
  869             f.message(channel,discoveryReply(f,remote,first,hello,4,candidate));
  870             var before=learnedCandidates(f);assertEquals(1,before.size());
  871             f.timers.advance(NeighborDiscovery.REFRESH);f.pump();var current=channel.extraWrites.getLast();long queryStarted=f.clock.get();
  872             assertNotEquals(first.requestId(),current.requestId());int writes=channel.extraWrites.size();
  873             var oldHello=UUID.randomUUID();assertNotEquals(hello,oldHello);
  874             if(kind.startsWith("rejected-")) {
  875                 var type=kind.equals("rejected-query")?MessageType.DISCOVERY_QUERY:MessageType.DISCOVERY_SNAPSHOT;
  876                 var envelope=new MessageCodec.ExtraEnvelope(2,type,current.requestId(),"B",remote,oldHello,"A",f.instance);
  877                 f.io.sink.rejected(channel,new MessageCodec.RejectedExtraContent(envelope,MessageCodec.ContentRejection.INVALID_MESSAGE),f.clock.get());f.pump();
  878             } else if(kind.equals("query")) {
  879                 f.message(channel,new ControlMessage(MessageType.DISCOVERY_QUERY,current.requestId(),"B",remote,
  880                     new DiscoveryMessage.Query(oldHello,"A",f.instance)));
  881             } else f.message(channel,discoveryReply(f,remote,current,oldHello,Long.MAX_VALUE,endpoint("OTHER",UUID.randomUUID(),18100)));
  882             assertDiscoverySessionUnchanged(f,channel,session);assertEquals(before,learnedCandidates(f),kind);
  883             assertEquals(writes,channel.extraWrites.size(),"Stale QUERY must not elicit a response");
  884             // An old inbound QUERY/rejection must not consume the current session's response budget.
  885             if(kind.endsWith("query")) {
  886                 f.message(channel,new ControlMessage(MessageType.DISCOVERY_QUERY,UUID.randomUUID(),"B",remote,
  887                     new DiscoveryMessage.Query(hello,"A",f.instance)));
  888                 assertEquals(writes+1,channel.extraWrites.size());assertEquals(MessageType.DISCOVERY_SNAPSHOT,channel.extraWrites.getLast().type());
  889             }
  890             f.timers.advance(NeighborDiscovery.TICK);f.pump();
  891             f.message(channel,discoveryReply(f,remote,current,hello,5,candidate));
  892             var after=learnedCandidates(f);assertEquals(1,after.size());var proof=after.getFirst().sources().getFirst();
  893             assertEquals(5,proof.generation());assertEquals(queryStarted,proof.queryStartedNanos());
  894             assertEquals(CandidateCache.TTL_NANOS,proof.ttlNanos());assertEquals(session.connectionId(),proof.source().connectionId());
  895             assertEquals(hello,proof.source().helloRequestId());assertTrue(proof.queryStartedNanos()>before.getFirst().sources().getFirst().queryStartedNanos());
  896             assertDiscoverySessionUnchanged(f,channel,session);
  897             f.timers.advance(NeighborDiscovery.REFRESH);f.pump();assertEquals(MessageType.DISCOVERY_QUERY,channel.extraWrites.getLast().type());
  898             assertNotEquals(current.requestId(),channel.extraWrites.getLast().requestId(),"No cooldown may delay the next refresh");
  899         }
  900     }
  901     @Test void D07eOldGenerationPreservesCurrentQueryUntilValidResponse() {
  902         for(long stale:List.of(1L,4L))try(var f=new Fixture("A")) {
  903             f.ready("B");var channel=f.outbound(true);var remote=UUID.randomUUID();f.ok(channel,remote);
  904             var session=f.manager.snapshot().get("B");f.timers.advance(NeighborDiscovery.TICK);f.pump();
  905             var first=channel.extraWrites.getLast();var hello=((DiscoveryMessage.Query)first.payload()).helloRequestId();
  906             var candidate=endpoint("S",UUID.randomUUID(),18000);
  907             f.message(channel,discoveryReply(f,remote,first,hello,4,candidate));var before=learnedCandidates(f);
  908             f.timers.advance(NeighborDiscovery.REFRESH);f.pump();var current=channel.extraWrites.getLast();long queryStarted=f.clock.get();
  909             assertNotEquals(first.requestId(),current.requestId());int writes=channel.extraWrites.size();
  910             f.message(channel,discoveryReply(f,remote,current,hello,stale,endpoint("OTHER",UUID.randomUUID(),18100)));
  911             assertEquals(before,learnedCandidates(f));assertDiscoverySessionUnchanged(f,channel,session);
  912             assertEquals(writes,channel.extraWrites.size());
  913             f.timers.advance(NeighborDiscovery.TICK);f.pump();
  914             f.message(channel,discoveryReply(f,remote,current,hello,5,candidate));
  915             var after=learnedCandidates(f);assertEquals(1,after.size());var proof=after.getFirst().sources().getFirst();
  916             assertEquals(5,proof.generation());assertEquals(queryStarted,proof.queryStartedNanos());
  917             assertEquals(CandidateCache.TTL_NANOS,proof.ttlNanos());assertEquals(session.connectionId(),proof.source().connectionId());
  918             assertTrue(proof.queryStartedNanos()>before.getFirst().sources().getFirst().queryStartedNanos());
```

## Additional temporal test consumer

`Projeto/src/test/java/pt/uminho/esr/ott/overlay/OverlayNodeMonitoringTest.java:188` · SHA-256 `00eb9b837ad4b2a46b7a3fa3c2bfbbfa3b6344e580bcd8c91571761819076892`

```text
  188     @Test @org.junit.jupiter.api.Timeout(30) void repairedHello20SessionGetsFreshMetricsWithoutBootstrapOrNewTransport() throws Exception {
  189         try (var graph = new NeighborDiscoveryTest.Graph(false)) {
  190             var nodes = new LinkedHashMap<String, OverlayNode>(); var log = new CopyOnWriteArrayList<NeighborManager.Event>();
  191             for (var entry : graph.configs.entrySet()) nodes.put(entry.getKey(), new OverlayNode(entry.getValue(), UUID.randomUUID(), log::add));
  192             try {
  193                 for (var node : nodes.values()) node.start();
  194                 for (var node : nodes.values()) node.start().toCompletableFuture().get(3, TimeUnit.SECONDS);
  195                 until(() -> nodes.entrySet().stream().allMatch(e -> e.getValue().snapshot().size() == graph.edges.get(e.getKey()).size()));
  196                 until(() -> nodes.get("C").candidates().toCompletableFuture().join().stream().anyMatch(c -> c.nodeId().equals("S"))
  197                         && nodes.get("S").candidates().toCompletableFuture().join().stream().anyMatch(c -> c.nodeId().equals("C")));
  198                 graph.bootstrap.close();
  199                 assertFalse(nodes.get("C").monitoringSnapshot().links().containsKey("S"), "candidate alone is not a session");
  200                 nodes.get("R1").close(); nodes.get("R2").close();
  201                 until(() -> nodes.get("C").snapshot().containsKey("S") && nodes.get("S").snapshot().containsKey("C"));
  202                 until(() -> nodes.get("C").monitoringSnapshot().links().containsKey("S")
  203                         && nodes.get("C").monitoringSnapshot().links().get("S").sampleCount() > 0);
  204                 assertEquals(nodes.get("C").snapshot().get("S"), nodes.get("C").monitoringSnapshot().links().get("S").session());
  205                 assertTrue(log.stream().anyMatch(e -> e instanceof NeighborManager.RepairStarted));
  206                 assertTrue(nodes.get("C").failure().isEmpty()); assertTrue(nodes.get("S").failure().isEmpty());
  207             } finally { for (var node : nodes.values()) node.close(); }
```

## R17 temporal precondition;historical cause unchanged

`Projeto/src/test/java/pt/uminho/esr/ott/routing/RecoveryTest.java:1304` · SHA-256 `7e1b8145517ddcea3e251403491402b434e5d5041b53a3224d71983889c140b5`

```text
 1304     }
 1305 
 1306 
 1307     @Test
 1308     @Timeout(45)
 1309     void r17TcpSequentialRelayFailuresConsumeExistingSourceClientRepairWithoutBootstrap() throws Exception
 1310     {
 1311         var graph = new TcpRig(false);
 1312         try(graph)
 1313         {
 1314             var source = graph.nodes.get("S");
 1315             var consumer = graph.nodes.get("C");
 1316             tcpAwait(() -> consumer.manager.candidates().toCompletableFuture().join().stream()
 1317                     .anyMatch(candidate -> candidate.nodeId().equals("S"))
 1318                     && source.manager.candidates().toCompletableFuture().join().stream()
 1319                     .anyMatch(candidate -> candidate.nodeId().equals("C")));
 1320             tcpAwait(() -> consumer.router.snapshot().routes().containsKey(A)
 1321                     && consumer.router.snapshot().routes().get(A).knownUpstream().isPresent());
 1322             var token = UUID.randomUUID();
 1323             var ticket = consumer.router.requestSubscription(A, token);
 1324             tcpAwait(() -> ticket.result().isPresent());
 1325             assertEquals(SubscriptionState.SUCCESS, result(ticket).state());
 1326             String first = consumer.forwarding().upstream().orElseThrow().nodeId();
 1327             String second = first.equals("R1") ? "R2" : "R1";
 1328             graph.bootstrap.close();
 1329             graph.stop(first);
 1330             tcpAwait(() -> consumer.forwarding() != null && !consumer.forwarding().path().contains(first));
 1331             graph.stop(second);
 1332             tcpAwait(() -> consumer.manager.snapshot().containsKey("S") && source.manager.snapshot().containsKey("C"));
 1333             tcpAwait(() -> consumer.forwarding() != null && consumer.forwarding().path().equals(List.of("S", "C")));
 1334             assertEquals(consumer.manager.snapshot().get("S"), consumer.forwarding().upstream().orElseThrow());
 1335             assertEquals(Set.of(token), consumer.forwarding().localConsumers());
 1336             assertEquals(source.forwarding().serverEpoch(), consumer.forwarding().serverEpoch());
 1337             assertTrue(source.received.stream().anyMatch(message -> message.type() == MessageType.ACTIVATE
 1338                     && message.senderId().equals("C")));
 1339             assertEquals(SubscriptionState.SUCCESS, result(ticket).state());
 1340             System.out.println("TCP_REPAIR_RECOVERY path=" + consumer.forwarding().path()
 1341                     + " session=" + consumer.forwarding().upstream().orElseThrow()
 1342                     + " epoch=" + consumer.forwarding().serverEpoch());
 1343             ticket.cancel();
 1344             tcpAwait(() -> consumer.forwarding() == null && source.forwarding() == null);
 1345         }
 1346         graph.assertPortsReleased();
 1347     }
```

## Real process test needs learning barrier

`Projeto/src/test/java/pt/uminho/esr/ott/integration/MultiStreamIntegrationTest.java:87` · SHA-256 `f715ccf6d0890c83b8a077250aa998beac8fb967c6e7842642afb5d798a791d6`

```text
   87     @Test
   88     void I21_I22_realRelayDeathsRecoverVideoDirectlyWithoutBootstrapOrNewPlay() throws Exception
   89     {
   90         try(var bench = new Bench(true))
   91         {
   92             bench.start();
   93             bench.nodes.get("C1").query("catalog", line -> line.startsWith("CATALOG_STREAM stream=" + uuid(1)), Duration.ofSeconds(25));
   94             bench.nodes.get("C2").query("catalog", line -> line.startsWith("CATALOG_STREAM stream=" + uuid(3)), Duration.ofSeconds(25));
   95             for(String client : List.of("C1", "C2"))
   96             {
   97                 for(String relay : client.equals("C1") ? List.of("R1", "R2") : List.of("R3", "R4"))
   98                 {
   99                     bench.nodes.get(client).query("neighbors", line -> line.startsWith("NEIGHBOR node=" + relay + " state=ACTIVE"), Duration.ofSeconds(15));
  100                 }
  101             }
  102             bench.play("C1", 1);
  103             bench.play("C2", 3);
  104             String first = bench.video("C1", 1);
  105             String second = bench.video("C2", 3);
  106             bench.nodes.get("B").finish();
  107             bench.nodes.get("R1").kill();
  108             bench.nodes.get("R3").kill();
  109             bench.video("C1", 1);
  110             bench.video("C2", 3);
  111             bench.nodes.get("R2").kill();
  112             bench.nodes.get("R4").kill();
  113             bench.nodes.get("C1").query("neighbors", line -> line.startsWith("NEIGHBOR node=S1 state=ACTIVE"), Duration.ofSeconds(30));
  114             bench.nodes.get("C2").query("neighbors", line -> line.startsWith("NEIGHBOR node=S2 state=ACTIVE"), Duration.ofSeconds(30));
  115             String recoveredFirst = bench.video("C1", 1);
  116             String recoveredSecond = bench.video("C2", 3);
  117             assertEquals(field(first, "epoch"), field(recoveredFirst, "epoch"));
  118             assertEquals(field(second, "epoch"), field(recoveredSecond, "epoch"));
  119             assertTrue(Long.parseLong(field(recoveredFirst, "frames")) > Long.parseLong(field(first, "frames")));
  120             assertTrue(Long.parseLong(field(recoveredSecond, "frames")) > Long.parseLong(field(second, "frames")));
  121             for(String client : List.of("C1", "C2"))
  122             {
  123                 assertEquals(1, bench.nodes.get(client).lines.stream()
  124                         .filter(line -> line.startsWith("PLAY ") && line.endsWith("requested=true")).count());
  125             }
```

## Inbound query during shutdown regression

`Projeto/src/test/java/pt/uminho/esr/ott/overlay/NeighborManagerLifecycleTest.java:358` · SHA-256 `c76bab7056a025467b4eff14d099b42bfecee2d5682b555ca739d2837361275b`

```text
  358     @Test void D10DiscoveryArrivingDuringShutdownCannotCloseBeforeLeaveFlush() {
  359         try(var f=new Fixture("A")) {
  360             var channel=active(f);var session=f.manager.snapshot().get("B");var token=channel.writes.getFirst().requestId();
  361             var shutdown=shutdown(f,BUDGET); // draining set, notification event still queued
  362             f.io.sink.message(channel,new ControlMessage(MessageType.DISCOVERY_QUERY,UUID.randomUUID(),"B",session.instanceId(),
  363                 new pt.uminho.esr.ott.protocol.DiscoveryMessage.Query(token,"A",f.instance)),f.clock.get());
  364             assertTrue(channel.open,"normal input after stopping admissions cannot preempt the leave writer");
  365             f.pump();var report=result(shutdown);assertEquals(MessageType.NODE_LEAVE,channel.last().type());
  366             assertEquals(NeighborManager.LeaveOutcome.LOCAL_WRITE_CONFIRMED,report.attempts().getFirst().outcome());
  367             assertFalse(channel.open);assertTrue(f.manager.awaitTermination(BUDGET));
  368         }
  369     }
  370 
  371     @Test void D19_repairedActiveSessionReceivesV2LeaveAndTerminatesWithinGlobalBudget()throws Exception {
  372         try(var f=new Fixture("Z")) {
  373             f.ready("R");var c=OverlayRecoveryTest.repair(f,"A",UUID.randomUUID(),18000,true);var session=f.manager.snapshot().get("A");
```
