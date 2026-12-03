package pt.uminho.esr.ott.app;

import java.awt.GraphicsEnvironment;
import java.lang.reflect.InvocationTargetException;
import java.security.MessageDigest;
import java.time.Duration;
import java.util.HexFormat;
import java.util.Objects;
import java.util.Optional;
import java.util.Set;
import java.util.HashSet;
import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicLong;
import java.util.concurrent.atomic.AtomicReference;
import java.util.concurrent.locks.LockSupport;
import java.util.function.Consumer;
import java.util.function.LongSupplier;
import java.util.function.Supplier;
import javax.swing.SwingUtilities;
import pt.uminho.esr.ott.client.FrameAssembler;
import pt.uminho.esr.ott.client.StreamingClient;
import pt.uminho.esr.ott.client.VideoPlayer;
import pt.uminho.esr.ott.config.NodeConfiguration;
import pt.uminho.esr.ott.overlay.OverlayNode;
import pt.uminho.esr.ott.routing.Route;
import pt.uminho.esr.ott.routing.RoutingService;
import pt.uminho.esr.ott.streaming.StreamForwarder;
import pt.uminho.esr.ott.streaming.StreamPacket;

final class ClientRuntime implements AutoCloseable, OverlayNode.LocalClientBinding
{
    //* === Atributos e Variáveis === *
    private static final long DNS_PERIOD = Duration.ofMillis(100).toNanos();
    private final AtomicReference<RoutingService.ClientProjection> projection = new AtomicReference<>();
    private final AtomicReference<RoutingService.ClientReceipt> receipt = new AtomicReference<>();
    private final AtomicReference<Pending> command = new AtomicReference<>();
    private final AtomicBoolean ownerStopped = new AtomicBoolean();
    private final AtomicBoolean closing = new AtomicBoolean();
    private final AtomicBoolean hostsDirty = new AtomicBoolean(true);
    private final AtomicReference<Throwable> failure = new AtomicReference<>();
    private final AtomicReference<Throwable> secondary = new AtomicReference<>();
    private final ArrayBlockingQueue<StreamForwarder.LocalDatagram> datagrams;
    private final LongSupplier clock;
    private final Consumer<Throwable> fatal;
    private final Duration shutdownTimeout;
    private final FrameAssembler.Limits limits;
    private final StreamingClient client;
    private final StreamingClient.CatalogPolicy catalogPolicy;
    private final Thread coordinator;
    private final boolean graphical;
    private final AtomicLong delivered = new AtomicLong();
    private final AtomicLong refused = new AtomicLong();
    private volatile String lastHash = "NONE";
    private volatile FrameAssembler assembler;
    private volatile RoutingService.LocalClientAccess access;
    private volatile OverlayNode.OwnerAccess owner;
    private volatile Consumer<Set<String>> warmup = hosts -> { };
    private volatile Supplier<RoutingService.Snapshot> authorization = () ->
    {
        var latest = projection.get();
        return latest == null ? RoutingService.emptySnapshot() : latest.snapshot();
    };
    private java.util.UUID assemblerStream;
    private volatile RoutingService.ClientGrant active;
    private StreamingClient.Context context;
    private FrameAssembler.ContextHandle assemblyContext;
    private long catalogRevision = -1;
    private long bindingRevision = -1;
    private long lastDns;
    private boolean dnsSeen;
    private boolean terminalApplied;



    //* === Construtores === *

    ClientRuntime(NodeConfiguration configuration, LongSupplier clock, Consumer<Throwable> fatal)
    {
        this(configuration, clock, fatal, !GraphicsEnvironment.isHeadless(),
                StreamingClient.CatalogPolicy.TRUST_CONFIRMED_CONTEXT);
    }


    ClientRuntime(NodeConfiguration configuration, LongSupplier clock, Consumer<Throwable> fatal,
            boolean graphical)
    {
        this(configuration, clock, fatal, graphical, StreamingClient.CatalogPolicy.REQUIRE_CATALOG);
    }


    ClientRuntime(NodeConfiguration configuration, LongSupplier clock, Consumer<Throwable> fatal,
            boolean graphical, StreamingClient.CatalogPolicy catalogPolicy)
    {
        this.catalogPolicy = Objects.requireNonNull(catalogPolicy);
        this.clock = Objects.requireNonNull(clock);
        this.fatal = Objects.requireNonNull(fatal);
        this.graphical = graphical;
        shutdownTimeout = configuration.runtime().control().shutdownTimeout();
        limits = new FrameAssembler.Limits(configuration.runtime().video().reassemblyMaxFrames(),
                configuration.runtime().video().reassemblyDeadline());
        datagrams = new ArrayBlockingQueue<>(configuration.runtime().video().egressCapacity());
        if(graphical)
        {
            var player = new AtomicReference<VideoPlayer>();
            try
            {
                if(SwingUtilities.isEventDispatchThread())
                    player.set(VideoPlayer.openOnEdt(this::request, shutdownTimeout, catalogPolicy));
                else
                    SwingUtilities.invokeAndWait(() -> player.set(VideoPlayer.openOnEdt(this::request, shutdownTimeout, catalogPolicy)));
            }
            catch(InterruptedException interrupted)
            {
                Thread.currentThread().interrupt();
                throw new IllegalStateException("GUI startup interrupted", interrupted);
            }
            catch(InvocationTargetException problem)
            {
                throw new IllegalStateException("GUI startup failed", problem.getCause());
            }
            client = player.get().client();
        }else{
            client = new StreamingClient(this::request, VideoPlayer.swingUi(), (state, image) -> { }, shutdownTimeout, catalogPolicy);
        }
        coordinator = new Thread(this::run, "ott-client-coordinator");
        coordinator.setDaemon(true);
        try
        {
            coordinator.start();
        }
        catch(RuntimeException | Error cause)
        {
            client.requestClose();
            throw cause;
        }
    }



    //* === Controlo === *

    @Override
    public RoutingService.LocalClientListener listener()
    {
        return new RoutingService.LocalClientListener()
        {
            public void onProjectionOnOwner(RoutingService.ClientProjection value)
            {
                projection.set(Objects.requireNonNull(value));
                signal();
            }

            public void onReceiptOnOwner(RoutingService.ClientReceipt value)
            {
                if(!receipt.compareAndSet(null, Objects.requireNonNull(value)))
                    throw new IllegalStateException("Client receipt slot occupied");
                signal();
            }

            public void onStoppedOnOwner()
            {
                ownerStopped.set(true);
                signal();
            }
        };
    }


    @Override
    public void bindOnOwner(RoutingService.LocalClientAccess access, OverlayNode.OwnerAccess owner)
    {
        if(!owner.isOwnerThread() || this.access != null)
            throw new IllegalStateException("Client binding requires its unique owner");
        this.owner = Objects.requireNonNull(owner);
        this.access = Objects.requireNonNull(access);
        signal();
    }


    private void request(StreamingClient.Operation operation, Consumer<StreamingClient.Reply> completion)
    {
        if(!command.compareAndSet(null, new Pending(operation, completion)))
            throw new IllegalStateException("Client command slot occupied");
        signal();
    }


    private void dispatch()
    {
        var pending = command.get();
        if(pending == null || pending.dispatched.get() || access == null || ownerStopped.get())
            return;
        if(closing.get() && pending.operation.action() == StreamingClient.Action.SUBSCRIBE)
        {
            if(command.compareAndSet(pending, null))
                pending.completion.accept(new StreamingClient.Reply(pending.operation.operationId(),
                        StreamingClient.ReplyKind.REFUSED, "CLOSING_BEFORE_ADMISSION"));
            return;
        }
        pending.dispatched.set(true);
        var operation = pending.operation;
        var selection = operation.selection();
        var request = new RoutingService.ClientCommand(operation.operationId(),
                operation.action() == StreamingClient.Action.SUBSCRIBE
                        ? RoutingService.ClientAction.SUBSCRIBE : RoutingService.ClientAction.RELEASE,
                selection.streamId(), selection.consumerToken(), selection.generation());
        if(!owner.offer(() -> access.requestOnOwner(request)))
            fail(new IllegalStateException("Client owner rejected request"));
    }


    private void completeReceipt()
    {
        var value = receipt.getAndSet(null);
        if(value == null)
            return;
        var pending = command.get();
        if(pending == null || !pending.dispatched.get()
                || !pending.operation.operationId().equals(value.operationId()))
            throw new IllegalStateException("Uncorrelated client receipt");
        if(!command.compareAndSet(pending, null))
            throw new IllegalStateException("Client reservation replaced");
        var kind = switch(value.kind())
        {
            case ADMITTED -> StreamingClient.ReplyKind.ADMITTED;
            case RELEASED -> StreamingClient.ReplyKind.RELEASED;
            case REFUSED -> StreamingClient.ReplyKind.REFUSED;
        };
        pending.completion.accept(new StreamingClient.Reply(value.operationId(), kind, value.detail()));
    }


    StreamingClient client()
    {
        return client;
    }


    boolean graphical()
    {
        return graphical;
    }



    //* === Dados e Contexto === *

    boolean deliver(StreamForwarder.LocalDatagram datagram)
    {
        Objects.requireNonNull(datagram);
        if(!current(datagram.grant()) || !datagram.grant().matches(datagram.confirmation()))
        {
            refused.incrementAndGet();
            return false;
        }
        if(!datagrams.offer(datagram))
        {
            refused.incrementAndGet();
            return false;
        }
        signal();
        return true;
    }


    private boolean current(RoutingService.ClientGrant grant)
    {
        if(closing.get() || failure.get() != null || grant == null)
            return false;
        var value = projection.get();
        if(value == null || !grant.validAt(authorization.get(), clock.getAsLong()))
            return false;
        var state = client.snapshot();
        if(state.phase() == StreamingClient.Phase.FAILED || state.closeRequested())
            return false;
        return state.admitted().filter(selection -> matches(grant, selection)).isPresent()
                && state.selection().filter(selection -> matches(grant, selection)).isPresent();
    }


    private static boolean matches(RoutingService.ClientGrant grant, StreamingClient.Selection selection)
    {
        return grant.streamId().equals(selection.streamId())
                && grant.consumerToken().equals(selection.consumerToken())
                && grant.generation() == selection.generation();
    }


    private void applyProjection()
    {
        var value = projection.get();
        if(value == null)
            return;
        if(value.revision() > catalogRevision)
        {
            catalogRevision = value.revision();
            client.publishCatalog(catalogRevision, value.snapshot().catalog());
        }
        var state = client.snapshot();
        var next = state.admitted()
                .filter(selection -> catalogPolicy == StreamingClient.CatalogPolicy.TRUST_CONFIRMED_CONTEXT
                        || Optional.ofNullable(state.catalog().get(selection.streamId()))
                        .filter(entry -> entry.metric().isPresent()).isPresent())
                .map(selection -> value.snapshot().clientGrants().get(selection.streamId()))
                .filter(this::current).orElse(null);
        if(next == active && (next == null || context != null && assemblyContext != null
                && state.serverEpoch().filter(next.serverEpoch()::equals).isPresent()))
            return;
        revoke();
        if(next == null)
            return;
        if(assembler == null || !next.streamId().equals(assemblerStream))
        {
            if(assembler != null)
                assembler.close();
            assembler = new FrameAssembler(next.streamId(), limits, clock, this::offer);
            assemblerStream = next.streamId();
        }
        var selection = state.admitted().orElseThrow();
        bindingRevision = Math.incrementExact(bindingRevision);
        var confirmed = client.confirm(selection, bindingRevision, next.serverEpoch());
        if(confirmed.isEmpty())
            return;
        var installed = assembler.installContext(bindingRevision, next.serverEpoch());
        assemblyContext = installed.handle().orElseThrow();
        context = confirmed.orElseThrow();
        active = next;
    }


    private void revoke()
    {
        active = null;
        if(assemblyContext != null)
            assembler.revoke(assemblyContext);
        assemblyContext = null;
        if(context != null)
            client.revoke(context);
        context = null;
        datagrams.clear();
    }


    private FrameAssembler.OfferResult offer(FrameAssembler.Frame frame)
    {
        if(!current(active) || context == null)
            return FrameAssembler.OfferResult.REFUSED;
        try
        {
            String hash = HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(frame.bytes()));
            if(!current(active) || !client.offer(context, frame))
                return FrameAssembler.OfferResult.REFUSED;
            lastHash = hash;
            delivered.incrementAndGet();
            return FrameAssembler.OfferResult.ADMITTED;
        }
        catch(java.security.NoSuchAlgorithmException impossible)
        {
            throw new IllegalStateException(impossible);
        }
    }


    private void process(StreamForwarder.LocalDatagram datagram)
    {
        if(datagram.grant() != active || !current(active))
        {
            refused.incrementAndGet();
            return;
        }
        try
        {
            var packet = StreamPacket.decode(datagram.bytes());
            if(current(active))
                assembler.accept(assemblyContext, packet);
        }
        catch(pt.uminho.esr.ott.protocol.ProtocolException invalid)
        {
            refused.incrementAndGet();
        }
    }



    //* === Coordenacao e Prazos === *

    void authorization(Supplier<RoutingService.Snapshot> current)
    {
        authorization = Objects.requireNonNull(current);
    }


    void warmup(Consumer<Set<String>> action)
    {
        warmup = Objects.requireNonNull(action);
        hostsDirty.set(true);
        signal();
    }


    private void signal()
    {
        Thread thread = coordinator;
        if(thread != null)
            LockSupport.unpark(thread);
    }


    private void run()
    {
        try
        {
            while(true)
            {
                try
                {
                    completeReceipt();
                    if(ownerStopped.get() && !terminalApplied)
                    {
                        terminalApplied = true;
                        command.set(null);
                        client.controlStopped();
                    }
                    if(client.snapshot().closeRequested())
                        closing.set(true);
                    dispatch();
                    applyProjection();
                    if(assemblyContext != null && current(active))
                        assembler.advanceTime(assemblyContext);
                    else if(active != null)
                        revoke();
                    for(int count = 0; count < 16; count++)
                    {
                        var datagram = datagrams.poll();
                        if(datagram == null)
                            break;
                        applyProjection();
                        process(datagram);
                    }
                    if(closing.get() && client.snapshot().admitted().isEmpty() && command.get() == null)
                        break;
                    refreshHosts();
                    if(datagrams.isEmpty())
                        LockSupport.parkNanos(this, nextDelay());
                    if(Thread.interrupted() && !closing.get())
                        throw new IllegalStateException("Client coordinator interrupted");
                }
                catch(RuntimeException | Error cause)
                {
                    fail(cause);
                    requestShutdown();
                }
            }
        }
        finally
        {
            try
            {
                revoke();
                if(assembler != null)
                    assembler.close();
            }
            catch(RuntimeException | Error cause)
            {
                fail(cause);
            }
        }
    }


    private void refreshHosts()
    {
        long now = clock.getAsLong();
        if(!hostsDirty.getAndSet(false) && dnsSeen && now - lastDns < DNS_PERIOD)
            return;
        dnsSeen = true;
        lastDns = now;
        Set<String> hosts = new HashSet<>();
        var value = projection.get();
        if(value != null)
        {
            for(var confirmation : value.snapshot().forwarding().values())
            {
                confirmation.visibleAt(now).ifPresent(current ->
                {
                    current.upstream().ifPresent(session -> hosts.add(session.endpoint().host()));
                    for(var child : current.downstreams().values())
                    {
                        hosts.add(child.child().endpoint().host());
                    }
                });
            }
        }
        warmup.accept(Set.copyOf(hosts));
    }


    private long nextDelay()
    {
        long now = clock.getAsLong();
        long delay = Math.max(1, DNS_PERIOD - (now - lastDns));
        if(assemblyContext != null)
        {
            var deadline = assembler.nextDeadline();
            if(deadline.isPresent())
                delay = Math.min(delay, Math.max(1, deadline.orElseThrow().remainingNanos(now)));
        }
        var value = projection.get();
        if(active != null && value != null)
        {
            Route.Confirmation confirmation = value.snapshot().forwarding().get(active.streamId());
            if(confirmation != null && confirmation.upstreamLease().isPresent())
                delay = Math.min(delay, Math.max(1, confirmation.upstreamLease().orElseThrow().remainingNanos(now)));
        }
        return delay;
    }



    //* === Falhas e Fecho === *

    private void fail(Throwable cause)
    {
        Throwable primary = failure.get();
        if(primary == null && failure.compareAndSet(null, cause))
        {
            try
            {
                fatal.accept(cause);
            }
            catch(RuntimeException | Error cleanup)
            {
                if(cleanup != cause)
                    secondary.compareAndSet(null, cleanup);
            }
            var borrowed = owner;
            if(borrowed != null)
            {
                try
                {
                    borrowed.fail(cause);
                }
                catch(RuntimeException | Error cleanup)
                {
                    if(cleanup != cause)
                        secondary.compareAndSet(null, cleanup);
                }
            }
        }else if(cause != failure.get()){
            secondary.compareAndSet(null, cause);
        }
    }


    Optional<Throwable> failure()
    {
        return Optional.ofNullable(failure.get()).or(client::failure);
    }


    Optional<Throwable> secondaryFailure()
    {
        return Optional.ofNullable(secondary.get()).or(client::secondaryFailure);
    }


    Optional<FrameAssembler.Snapshot> assemblySnapshot()
    {
        var current = assembler;
        return current == null ? Optional.empty() : Optional.of(current.snapshot());
    }


    String status()
    {
        var state = client.snapshot();
        return "VIDEO phase=" + state.phase()
                + " authorityValid=" + current(active)
                + " clientDetail=" + state.detail().replaceAll("[^A-Za-z0-9_:-]", "_") + " selection="
                + state.selection().map(selection -> selection.streamId().toString()).orElse("NONE")
                + " epoch=" + state.serverEpoch().map(Object::toString).orElse("NONE")
                + " admitted=" + state.admitted().map(selection -> selection.streamId().toString()).orElse("NONE")
                + " consumer=" + state.admitted().map(selection -> selection.consumerToken().toString()).orElse("NONE")
                + " grantRevision=" + Optional.ofNullable(active).map(grant -> Long.toString(grant.revision())).orElse("NONE")
                + " frames=" + delivered.get() + " presented=" + state.presented()
                + " lastFrameSha256=" + lastHash + " refused=" + refused.get()
                + " queued=" + datagrams.size() + " workerTerminated=" + state.workerTerminated()
                + " coordinatorTerminated=" + !coordinator.isAlive() + " graphical=" + graphical;
    }


    void requestShutdown()
    {
        closing.set(true);
        client.requestClose();
        signal();
    }


    @FunctionalInterface
    interface TerminationWaiter
    {
        void join(Thread thread, long nanos) throws InterruptedException;
    }


    boolean awaitTermination(Duration budget)
    {
        return awaitTermination(budget, System::nanoTime,
                (thread, nanos) -> thread.join(nanos / 1_000_000L, (int)(nanos % 1_000_000L)));
    }


    boolean awaitTermination(Duration budget, LongSupplier waitClock, TerminationWaiter waiter)
    {
        if(SwingUtilities.isEventDispatchThread() || Thread.currentThread() == coordinator)
            throw new IllegalStateException("Cannot wait on client owner/UI");
        long began = waitClock.getAsLong();
        long total = budget.toNanos();
        if(total < 0)
            throw new IllegalArgumentException("Negative shutdown budget");
        try
        {
            long left = Math.max(0, total - (waitClock.getAsLong() - began));
            if(coordinator.isAlive() && left > 0)
                waiter.join(coordinator, left);
            left = Math.max(0, total - (waitClock.getAsLong() - began));
            if(left > 0)
                client.awaitTermination(Duration.ofNanos(left));
            return terminationComplete();
        }
        catch(InterruptedException interrupted)
        {
            Thread.currentThread().interrupt();
            return false;
        }
    }


    private boolean terminationComplete()
    {
        if(coordinator.isAlive() || !client.snapshot().shutdownComplete())
            return false;
        var assembly = assemblySnapshot();
        return command.get() == null && receipt.get() == null && datagrams.isEmpty()
                && assembly.map(state -> state.context().isEmpty() && state.assemblies() == 0
                        && state.reservedBytes() == 0).orElse(true);
    }


    @Override
    public void close()
    {
        requestShutdown();
        awaitTermination(shutdownTimeout);
    }



    //* === Auxiliar === *

    private static final class Pending
    {
        private final StreamingClient.Operation operation;
        private final Consumer<StreamingClient.Reply> completion;
        private final AtomicBoolean dispatched = new AtomicBoolean();

        private Pending(StreamingClient.Operation operation, Consumer<StreamingClient.Reply> completion)
        {
            this.operation = Objects.requireNonNull(operation);
            this.completion = Objects.requireNonNull(completion);
        }
    }
}
