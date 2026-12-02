import pt.uminho.esr.ott.overlay.Neighbor;
import pt.uminho.esr.ott.overlay.NodeRole;
import pt.uminho.esr.ott.overlay.OverlayNode;
import pt.uminho.esr.ott.protocol.ControlMessage;
import pt.uminho.esr.ott.routing.Route;
import pt.uminho.esr.ott.routing.RoutingService;
import pt.uminho.esr.ott.routing.Subscription;
import pt.uminho.esr.ott.server.StreamingServer;
import pt.uminho.esr.ott.server.VideoSource;

import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import java.util.function.BooleanSupplier;
import java.util.function.LongSupplier;

public final class ProducerManual
{
    //* === Atributos e Variáveis === *
    private static final UUID A = UUID.fromString("11111111-1111-4111-8111-111111111111");
    private static final UUID B = UUID.fromString("22222222-2222-4222-8222-222222222222");
    private static final UUID EPOCH = UUID.fromString("aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa");
    private static final long GAP = 100_000_000L;
    private final Path run;
    private final PrintWriter trace;
    private final Clock clock = new Clock();
    private final List<TrackedHandle> handles = new CopyOnWriteArrayList<>();
    private final List<Offer> offers = new CopyOnWriteArrayList<>();
    private final List<Throwable> fatals = new CopyOnWriteArrayList<>();
    private final Map<UUID, List<String>> fixtureHashes = new HashMap<>();
    private final Map<UUID, Long> versions = new HashMap<>();
    private final Map<UUID, Boolean> available = new ConcurrentHashMap<>();
    private final Map<UUID, Route.Confirmation> confirmations = new HashMap<>();
    private final AtomicInteger handleIds = new AtomicInteger();
    private final AtomicInteger bindCalls = new AtomicInteger();
    private final AtomicInteger eventCount = new AtomicInteger();
    private ThreadPoolExecutor owner;
    private volatile Thread ownerThread;
    private RoutingService.LocalSourceListener listener;
    private StreamingServer.PreparedSources prepared;
    private StreamingServer server;
    private StreamingServer.ShutdownBudget budget;
    private Map<String, Object> cleanupResult;



    //* === Construtores === *

    private ProducerManual(Path run) throws IOException
    {
        this.run = run.toAbsolutePath();
        trace = new PrintWriter(Files.newBufferedWriter(this.run.resolve("producer-events.jsonl"),
                StandardCharsets.UTF_8, StandardOpenOption.CREATE_NEW), true);
    }



    //* === Auxiliar === *

    private static void require(boolean valid, String detail)
    {
        if(!valid)
            throw new IllegalStateException(detail);
    }


    private static String hash(byte[] bytes) throws Exception
    {
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(bytes));
    }


    private static String json(Object value)
    {
        if(value == null)
            return "null";
        if(value instanceof Number || value instanceof Boolean)
            return value.toString();
        if(value instanceof Map<?, ?> map)
        {
            var parts = new ArrayList<String>();
            map.forEach((key, item) -> parts.add(json(key.toString()) + ":" + json(item)));
            return "{" + String.join(",", parts) + "}";
        }
        if(value instanceof Iterable<?> values)
        {
            var parts = new ArrayList<String>();
            values.forEach(item -> parts.add(json(item)));
            return "[" + String.join(",", parts) + "]";
        }
        return "\"" + value.toString().replace("\\", "\\\\").replace("\"", "\\\"")
                .replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t") + "\"";
    }


    private synchronized void event(String kind, Object... pairs)
    {
        require(eventCount.incrementAndGet() <= 512, "Bounded event log exhausted");
        var row = new LinkedHashMap<String, Object>();
        row.put("event", kind);
        row.put("clockNanos", clock.getAsLong());
        row.put("thread", Thread.currentThread().getName());
        for(int i = 0; i < pairs.length; i += 2)
            row.put(pairs[i].toString(), pairs[i + 1]);
        trace.println(json(row));
        require(!trace.checkError(), "Event log write failed");
    }


    private void waitFor(BooleanSupplier condition, String detail) throws Exception
    {
        long deadline = System.nanoTime() + TimeUnit.SECONDS.toNanos(3);
        while(!condition.getAsBoolean() && System.nanoTime() < deadline)
        {
            require(fatals.isEmpty(), "Unexpected producer fatal: " + fatals);
            Thread.sleep(5);
        }
        require(condition.getAsBoolean(), "Observation timeout: " + detail);
    }


    private void onOwner(Runnable task) throws Exception
    {
        long remaining = budget == null ? TimeUnit.SECONDS.toNanos(3) : budget.remainingNanos(clock.getAsLong());
        require(remaining > 0, "Owner budget exhausted");
        owner.submit(task).get(remaining, TimeUnit.NANOSECONDS);
    }


    private void quiet(int expectedA, int expectedB) throws Exception
    {
        onOwner(() -> {});
        Thread.sleep(150);
        onOwner(() -> {});
        require(count(A) == expectedA && count(B) == expectedB, "Unexpected offer in stationary-clock interval");
        require(fatals.isEmpty() && server.failure().isEmpty(), "Producer reported a failure");
    }


    private int count(UUID stream)
    {
        return (int) offers.stream().filter(o -> o.stream().equals(stream)).count();
    }


    private int reads(UUID stream)
    {
        return handles.stream().filter(h -> h.stream.equals(stream) && !h.qualificationNegative)
                .mapToInt(h -> h.reads.get()).sum();
    }


    private Map<String, Object> snapshot()
    {
        var m = server.metrics();
        var allHandles = new ArrayList<Map<String, Object>>();
        for(TrackedHandle h : handles)
            allHandles.add(Map.of("id", h.id, "stream", h.stream, "reads", h.reads.get(),
                    "closes", h.closes.get(), "state", h.state(), "negativeQualification", h.qualificationNegative));
        return Map.of("offersA", count(A), "offersB", count(B), "readsA", reads(A), "readsB", reads(B),
                "clockNanos", clock.getAsLong(), "available", new TreeMap<>(available), "handles", allHandles,
                "metrics", Map.of("readFrames", m.readFrames(), "attemptedFrames", m.attemptedFrames(),
                        "admittedFrames", m.admittedFrames(), "loops", m.loops(), "eofs", m.eofs(),
                        "sourceErrors", m.sourceErrors(), "refusedFrames", m.refusedFrames()));
    }


    private StreamingServer.SourcePlan plan(String name, UUID stream, boolean loop)
    {
        return new StreamingServer.SourcePlan(run, Path.of(name), stream, "S0", 10, loop, 99999);
    }


    private TrackedHandle open(StreamingServer.SourcePlan plan, boolean negative) throws VideoSource.SourceException
    {
        var handle = new TrackedHandle(plan.streamId(), StreamingServer.SourceHandle.open(plan), negative);
        handles.add(handle);
        event("handle_open", "id", handle.id, "stream", plan.streamId(), "negativeQualification", negative);
        return handle;
    }


    private void fixture(String name, UUID stream, int... colors) throws Exception
    {
        var hashes = new ArrayList<String>();
        try(var output = Files.newOutputStream(run.resolve(name), StandardOpenOption.CREATE_NEW))
        {
            for(int color : colors)
            {
                var image = new BufferedImage(2, 2, BufferedImage.TYPE_INT_RGB);
                var encoded = new ByteArrayOutputStream();
                try
                {
                    for(int y = 0; y < 2; y++)
                        for(int x = 0; x < 2; x++)
                            image.setRGB(x, y, color);
                    require(ImageIO.write(image, "JPEG", encoded), "No JPEG writer");
                }
                finally
                {
                    image.flush();
                }
                byte[] jpeg = encoded.toByteArray();
                output.write(String.format(Locale.ROOT, "%05d", jpeg.length).getBytes(StandardCharsets.US_ASCII));
                output.write(jpeg);
                hashes.add(hash(jpeg));
            }
        }
        require(new HashSet<>(hashes).size() == colors.length, "Fixture frames must be distinct");
        fixtureHashes.put(stream, List.copyOf(hashes));
        event("fixture", "stream", stream, "file", name, "dimensions", "2x2", "frames", colors.length,
                "JPEG_sha256", hashes, "file_sha256", hash(Files.readAllBytes(run.resolve(name))));
    }


    private void demand(UUID stream, boolean active) throws Exception
    {
        onOwner(() ->
        {
            long version = versions.merge(stream, 1L, Long::sum);
            if(active)
            {
                UUID instance = UUID.fromString("bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb");
                var endpoint = new ControlMessage.Endpoint("C0", instance, "127.0.0.1", 19001, 19002, NodeRole.CLIENT);
                var session = new Neighbor.Session("C0", instance, UUID.randomUUID(), endpoint);
                var lease = new Subscription.Lease(clock.getAsLong(), TimeUnit.SECONDS.toNanos(60));
                var sub = new Subscription(stream, EPOCH, session, UUID.randomUUID(), 1L, UUID.randomUUID(),
                        List.of("S0", "C0"), 5000, Subscription.State.ACTIVE, Optional.of(lease));
                confirmations.put(stream, new Route.Confirmation(stream, "S0", EPOCH, true, Optional.empty(),
                        List.of("S0"), Map.of("C0", sub), Set.of(), Optional.empty(), version));
            }
            else
                confirmations.remove(stream);
            listener.onDemandChangedOnOwner(stream);
            event("controlled_demand", "stream", stream, "active", active, "version", version);
        });
    }


    private void tick(int expectedA, int expectedB, long nanos) throws Exception
    {
        clock.advance(nanos);
        event("clock_advance", "deltaNanos", nanos);
        waitFor(() -> count(A) >= expectedA && count(B) >= expectedB, "next paced offers");
        quiet(expectedA, expectedB);
    }



    //* === Lógica === *

    private Map<String, Object> qualify() throws Exception
    {
        fixture("loop-A.Mjpeg", A, 0xff0000, 0x00ff00, 0x0000ff, 0xffff00);
        fixture("eof-B.Mjpeg", B, 0xffffff, 0x000000);
        var goodRead = new CountDownLatch(1);
        try
        {
            var impossible = StreamingServer.prepare(List.of(plan("loop-A.Mjpeg", A, true),
                    plan("missing.Mjpeg", B, false)), p ->
            {
                if(p.streamId().equals(B))
                {
                    try
                    {
                        require(goodRead.await(3, TimeUnit.SECONDS), "Good qualification frame not observed");
                    }
                    catch(InterruptedException e)
                    {
                        Thread.currentThread().interrupt();
                        throw new IllegalStateException(e);
                    }
                }
                var h = open(p, true);
                h.firstRead = goodRead;
                return h;
            }, new AtomicBoolean(), clock);
            impossible.close();
            throw new IllegalStateException("Missing source was accepted");
        }
        catch(StreamingServer.PreparationException expected)
        {
            require(expected.getCause() instanceof VideoSource.SourceException, "Wrong qualification failure");
            require(expected.cleanupOutcomes().get(A) == StreamingServer.CleanupOutcome.CLOSED,
                    "Qualified handle not cleaned after missing source");
            require(expected.cleanupOutcomes().get(B) == StreamingServer.CleanupOutcome.NOT_OPENED,
                    "Missing source unexpectedly opened");
            event("expected_qualification_negative", "cause", expected.getCause(), "cleanup", expected.cleanupOutcomes(),
                    "bindingCalls", bindCalls.get(), "offers", offers.size());
        }
        require(bindCalls.get() == 0 && offers.isEmpty(), "Binding/output before qualification");
        prepared = StreamingServer.prepare(List.of(plan("loop-A.Mjpeg", A, true), plan("eof-B.Mjpeg", B, false)),
                p -> open(p, false), new AtomicBoolean(), clock);
        require(prepared.size() == 2 && reads(A) == 1 && reads(B) == 1, "First-frame qualification mismatch");
        server = new StreamingServer(prepared, emission ->
        {
            require(Thread.currentThread() == ownerThread, "FramePort called outside controlled owner");
            require(offers.size() < 64, "Bounded offer collection exhausted");
            try
            {
                UUID stream = emission.streamId();
                long ordinal = count(stream);
                String actualHash = hash(emission.jpegBytes());
                var expectedHashes = fixtureHashes.get(stream);
                require(emission.frameSeq() == ordinal && emission.timestampNanos() == ordinal * GAP,
                        "Sequence/timeline reset, skip or duplication");
                require(actualHash.equals(expectedHashes.get((int) (ordinal % expectedHashes.size()))),
                        "Source cursor/hash differs from independent fixture order");
                offers.add(new Offer(stream, emission.frameSeq(), emission.timestampNanos(), actualHash));
                event("frame_offer", "stream", stream, "frameSeq", emission.frameSeq(),
                        "timestampNanos", emission.timestampNanos(), "JPEG_sha256", actualHash,
                        "confirmationRevision", emission.confirmation().revision(), "admission", "ADMITTED_CONTROLLED_PORT");
                return StreamingServer.FrameAdmission.ADMITTED;
            }
            catch(Exception e)
            {
                throw new IllegalStateException(e);
            }
        }, fatals::add, clock);
        event("qualification_pass", "sources", prepared.size(), "readsA", reads(A), "readsB", reads(B),
                "bindingCalls", bindCalls.get(), "offers", offers.size());
        return snapshot();
    }


    private Map<String, Object> noDemand() throws Exception
    {
        owner = new ThreadPoolExecutor(1, 1, 0L, TimeUnit.MILLISECONDS, new ArrayBlockingQueue<>(64), task ->
        {
            var thread = new Thread(task, "producer-manual-owner");
            ownerThread = thread;
            return thread;
        }, new ThreadPoolExecutor.AbortPolicy());
        available.put(A, true);
        available.put(B, true);
        var access = new RoutingService.LocalSourceAccess()
        {
            public UUID serverEpoch() { return EPOCH; }
            public RoutingService.SourceDemand observeOnOwner(UUID stream)
            {
                require(Thread.currentThread() == ownerThread, "Demand observed outside owner");
                return new RoutingService.SourceDemand(stream, EPOCH, clock.getAsLong(),
                        versions.getOrDefault(stream, 0L), available.get(stream), Optional.ofNullable(confirmations.get(stream)));
            }
            public RoutingService.AvailabilityOutcome setAvailableOnOwner(UUID stream, UUID epoch, boolean value)
            {
                require(Thread.currentThread() == ownerThread, "Availability changed outside owner");
                if(!EPOCH.equals(epoch))
                    return RoutingService.AvailabilityOutcome.STALE;
                boolean previous = available.put(stream, value);
                event("availability", "stream", stream, "available", value, "epoch", epoch);
                return previous == value ? RoutingService.AvailabilityOutcome.ALREADY_APPLIED : RoutingService.AvailabilityOutcome.APPLIED;
            }
        };
        var port = new OverlayNode.OwnerAccess()
        {
            public boolean isOwnerThread() { return Thread.currentThread() == ownerThread; }
            public boolean offer(Runnable task)
            {
                try
                {
                    owner.execute(task);
                    return true;
                }
                catch(RejectedExecutionException e)
                {
                    return false;
                }
            }
            public void fail(Throwable cause) { fatals.add(cause); }
        };
        onOwner(() ->
        {
            listener = server.localSourceBinding().bindOnOwner(access, port);
            bindCalls.incrementAndGet();
        });
        clock.advance(TimeUnit.SECONDS.toNanos(3));
        quiet(0, 0);
        require(reads(A) == 1 && reads(B) == 1, "Read without confirmed demand");
        return snapshot();
    }


    private Map<String, Object> cadence() throws Exception
    {
        demand(A, true);
        waitFor(() -> count(A) == 1, "retained qualified frame");
        quiet(1, 0);
        require(reads(A) == 1 && reads(B) == 1, "Retained first frame unexpectedly reread");
        tick(2, 0, GAP);
        require(reads(A) == 2 && reads(B) == 1, "Cursor not at second frame");
        return snapshot();
    }


    private Map<String, Object> pauseResume() throws Exception
    {
        demand(A, false);
        clock.advance(TimeUnit.SECONDS.toNanos(5));
        quiet(2, 0);
        require(reads(A) == 2 && reads(B) == 1, "Read or cursor advance while paused");
        event("pause_observed", "snapshot", snapshot());
        demand(A, true);
        waitFor(() -> count(A) == 3, "resume retained cursor at frame2");
        quiet(3, 0);
        require(reads(A) == 3, "Resume must read only next source frame");
        tick(4, 0, GAP);
        return snapshot();
    }


    private Map<String, Object> loopAndEof() throws Exception
    {
        tick(5, 0, GAP);
        require(server.metrics().loops() == 1, "Loop boundary not traversed");
        demand(B, true);
        waitFor(() -> count(B) == 1, "B retained first frame");
        quiet(5, 1);
        tick(6, 2, GAP);
        clock.advance(GAP);
        waitFor(() -> count(A) >= 7 && !available.get(B), "isolated B EOF withdrawal");
        quiet(7, 2);
        require(available.get(A) && server.metrics().eofs() == 1, "EOF affected another stream");
        tick(8, 2, GAP);
        tick(9, 2, 40 * GAP);
        event("late_clock_one_attempt", "snapshot", snapshot(), "missedPeriods", 40);
        tick(10, 2, GAP);
        require(server.metrics().loops() == 2 && server.metrics().eofs() == 1, "Loop/EOF counters mismatch");
        return snapshot();
    }


    private Map<String, Object> cleanup() throws Exception
    {
        if(cleanupResult != null)
            return cleanupResult;
        clock.realtime();
        budget = StreamingServer.ShutdownBudget.start(clock.getAsLong(), Duration.ofSeconds(2));
        var result = new LinkedHashMap<String, Object>();
        cleanupResult = result;
        if(server != null)
        {
            server.requestShutdown(budget);
            var status = server.awaitTermination(budget);
            result.put("producerComplete", status.complete());
            result.put("coordinatorStopped", status.coordinatorStopped());
            result.put("workersAlive", status.workersAlive());
            result.put("cleanupOutcomes", status.cleanupOutcomes());
            if(!status.complete())
                result.put("failure", "Incomplete physical producer termination");
        }
        if(prepared != null)
            prepared.close();
        if(owner != null)
        {
            owner.shutdown();
            long remaining = budget.remainingNanos(clock.getAsLong());
            result.put("ownerTerminated", owner.awaitTermination(remaining, TimeUnit.NANOSECONDS));
        }
        else
            result.put("ownerTerminated", true);
        var states = new ArrayList<Map<String, Object>>();
        boolean handlesClosed = true;
        for(TrackedHandle h : handles)
        {
            boolean ended = h.state() == VideoSource.State.END || h.state() == VideoSource.State.CLOSED;
            handlesClosed &= ended && h.closes.get() > 0;
            states.add(Map.of("id", h.id, "stream", h.stream, "state", h.state(), "closeCalls", h.closes.get()));
        }
        result.put("handles", states);
        result.put("allHandlesTerminal", handlesClosed);
        result.put("globalBudgetNanos", TimeUnit.SECONDS.toNanos(2));
        result.put("remainingNanos", budget.remainingNanos(clock.getAsLong()));
        result.put("clockMode", "real elapsed anchored at last controlled time;single shutdown budget");
        event("cleanup", "result", result);
        Files.writeString(run.resolve("cleanup.json"), json(result) + "\n", StandardOpenOption.CREATE_NEW);
        require(handlesClosed && Boolean.TRUE.equals(result.get("ownerTerminated"))
                && (server == null || Boolean.TRUE.equals(result.get("producerComplete"))), "Incomplete physical cleanup: " + result);
        return result;
    }


    public static void main(String[] args) throws Exception
    {
        require(args.length == 2, "Expected run directory and fixed JAR path");
        Path origin = Path.of(StreamingServer.class.getProtectionDomain().getCodeSource().getLocation().toURI()).toRealPath();
        require(origin.equals(Path.of(args[1]).toRealPath()), "StreamingServer was not loaded from fixed JAR");
        var manual = new ProducerManual(Path.of(args[0]));
        Throwable primary = null;
        int nextStage = 1;
        try(var input = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8)))
        {
            System.out.println("PRODUCER_READY " + json(Map.of("classOrigin", origin.toString(), "controlledNetwork", "none;no sockets", "stages", 6)));
            String line;
            while((line = input.readLine()) != null && !line.equals("QUIT"))
            {
                require(line.equals("STAGE " + nextStage), "Invalid or repeated stage command");
                var result = switch(nextStage)
                {
                    case 1 -> manual.qualify();
                    case 2 -> manual.noDemand();
                    case 3 -> manual.cadence();
                    case 4 -> manual.pauseResume();
                    case 5 -> manual.loopAndEof();
                    case 6 -> manual.cleanup();
                    default -> throw new IllegalStateException("All stages already executed");
                };
                System.out.println("PRODUCER_STAGE_PASS " + json(Map.of("stage", nextStage++, "observed", result)));
            }
        }
        catch(Throwable failure)
        {
            primary = failure;
            System.out.println("PRODUCER_FAILURE " + json(Map.of("primary", failure.toString())));
            failure.printStackTrace(System.out);
        }
        finally
        {
            try
            {
                manual.cleanup();
            }
            catch(Throwable secondary)
            {
                if(primary == null)
                    primary = secondary;
                else if(primary != secondary)
                    primary.addSuppressed(secondary);
                secondary.printStackTrace(System.out);
            }
            manual.trace.close();
        }
        System.out.println("PRODUCER_EXIT " + json(Map.of("exit", primary == null ? 0 : 1, "stagesExecuted", nextStage - 1)));
        System.exit(primary == null ? 0 : 1);
    }



    //* === Auxiliar === *

    private record Offer(UUID stream, long seq, long timestamp, String sha256) {}


    private static final class Clock implements LongSupplier
    {
        private final AtomicLong logical = new AtomicLong(1_000_000_000L);
        private volatile long realAnchor;
        private volatile boolean real;

        public long getAsLong()
        {
            return logical.get() + (real ? System.nanoTime() - realAnchor : 0L);
        }

        void advance(long nanos)
        {
            require(!real && nanos >= 0, "Invalid controlled clock advance");
            logical.addAndGet(nanos);
        }

        void realtime()
        {
            require(!real, "Shutdown clock may only be anchored once");
            realAnchor = System.nanoTime();
            real = true;
        }
    }


    private final class TrackedHandle implements StreamingServer.SourceHandle
    {
        private final int id = handleIds.incrementAndGet();
        private final UUID stream;
        private final StreamingServer.SourceHandle delegate;
        private final boolean qualificationNegative;
        private final AtomicInteger reads = new AtomicInteger();
        private final AtomicInteger closes = new AtomicInteger();
        private CountDownLatch firstRead;

        TrackedHandle(UUID stream, StreamingServer.SourceHandle delegate, boolean negative)
        {
            this.stream = stream;
            this.delegate = delegate;
            qualificationNegative = negative;
        }

        public Optional<VideoSource.Frame> nextFrame() throws VideoSource.SourceException
        {
            reads.incrementAndGet();
            var result = delegate.nextFrame();
            try
            {
                event("source_read", "id", id, "stream", stream, "present", result.isPresent(),
                        "index", result.map(VideoSource.Frame::index).orElse(-1L),
                        "prefixOffset", result.map(VideoSource.Frame::prefixOffset).orElse(-1L),
                        "JPEG_sha256", result.isPresent() ? hash(result.orElseThrow().bytes()) : "EOF", "state", state());
            }
            catch(Exception e)
            {
                throw new IllegalStateException(e);
            }
            if(firstRead != null)
                firstRead.countDown();
            return result;
        }

        public VideoSource.State state() { return delegate.state(); }

        public void close() throws VideoSource.SourceException
        {
            closes.incrementAndGet();
            delegate.close();
            event("source_close", "id", id, "stream", stream, "state", state(), "closeCalls", closes.get());
        }
    }
}
