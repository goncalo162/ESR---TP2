package pt.uminho.esr.ott.client;

import java.awt.Point;
import java.awt.image.BufferedImage;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.time.Duration;
import java.util.Iterator;
import java.util.Map;
import java.util.Objects;
import java.util.Optional;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicReference;
import java.util.function.Consumer;
import java.util.function.LongSupplier;
import javax.imageio.ImageIO;
import javax.imageio.ImageReadParam;
import javax.imageio.ImageReader;
import javax.imageio.ImageTypeSpecifier;
import javax.imageio.stream.ImageInputStream;
import javax.imageio.stream.MemoryCacheImageInputStream;
import pt.uminho.esr.ott.streaming.StreamCatalog;
import pt.uminho.esr.ott.streaming.StreamPacket;

/** Autonomous presenter. Control callbacks and trusted contexts must be supplied by an adapter. */
public final class StreamingClient implements AutoCloseable
{
    //* === Atributos e Variáveis === *
    public static final int MAX_DIMENSION = 4096;
    public static final long MAX_PIXELS = 4_194_304L;
    public static final long MAX_RASTER_BYTES = 16_777_216L;
    private final Object lock = new Object();
    private final ControlPort control;
    private final UiPort ui;
    private final View view;
    private final CatalogPolicy catalogPolicy;
    private final ReaderFactory readers;
    private final LongSupplier clock;
    private final long shutdownNanos;
    private final Thread worker;

    private Map<UUID, StreamCatalog.Entry> catalog = Map.of();
    private long catalogRevision = -1;
    private long generation = -1;
    private long contextRevision = -1;
    private long acceptedSequence = -1;
    private long presentedSequence = -1;
    private UUID sequenceEpoch;
    private UUID sequenceStream;
    private Selection desired;
    private Selection admitted;
    private Operation operation;
    private Context context;
    private FrameItem pending;
    private ImageItem ready;
    private ImageItem displayed;
    private boolean decoding;
    private boolean uiQueued;
    private boolean schedulingUi;
    private boolean uiDirty;
    private boolean rendering;
    private boolean viewClosed;
    private boolean closing;
    private boolean terminated;
    private boolean controlStopped;
    private boolean releaseRefused;
    private boolean unavailable;
    private long closeBegan;
    private String detail = "IDLE";
    private Throwable failure;
    private Throwable secondaryFailure;
    private long acceptedFrames;
    private long replacedFrames;
    private long invalidFrames;
    private long presentedFrames;



    //* === Construtores === *

    public StreamingClient(ControlPort control, UiPort ui, View view, Duration shutdownBudget)
    {
        this(control, ui, view, shutdownBudget, System::nanoTime, StreamingClient::jpegReader, true);
    }


    public StreamingClient(ControlPort control, UiPort ui, View view, Duration shutdownBudget,
            CatalogPolicy catalogPolicy)
    {
        this(control, ui, view, shutdownBudget, System::nanoTime, StreamingClient::jpegReader, true, catalogPolicy);
    }


    StreamingClient(ControlPort control, UiPort ui, View view, Duration shutdownBudget,
            LongSupplier clock, ReaderFactory readers, boolean threaded)
    {
        this(control, ui, view, shutdownBudget, clock, readers, threaded, CatalogPolicy.REQUIRE_CATALOG);
    }


    StreamingClient(ControlPort control, UiPort ui, View view, Duration shutdownBudget,
            LongSupplier clock, ReaderFactory readers, boolean threaded, CatalogPolicy catalogPolicy)
    {
        this.catalogPolicy = Objects.requireNonNull(catalogPolicy);
        this.control = Objects.requireNonNull(control);
        this.ui = Objects.requireNonNull(ui);
        this.view = Objects.requireNonNull(view);
        this.clock = Objects.requireNonNull(clock);
        this.readers = Objects.requireNonNull(readers);
        shutdownNanos = positiveNanos(shutdownBudget);
        worker = threaded ? new Thread(this::workLoop, "ott-client-decode") : null;
        if(worker != null)
        {
            worker.setDaemon(true);
            worker.start();
        }
    }



    //* === Contratos === *

    public enum CatalogPolicy { REQUIRE_CATALOG, TRUST_CONFIRMED_CONTEXT }


    public enum Phase { IDLE, WAITING, PLAYING, UNAVAILABLE, STOPPING, CLOSED, FAILED }
    public enum Action { SUBSCRIBE, RELEASE }
    public enum ReplyKind { ADMITTED, RELEASED, REFUSED, UNWIRED }


    public record Selection(UUID streamId, UUID consumerToken, long generation)
    {
        public Selection
        {
            Objects.requireNonNull(streamId);
            Objects.requireNonNull(consumerToken);
            if(generation < 0)
                throw new IllegalArgumentException("Negative selection generation");
        }
    }


    public record Operation(UUID operationId, Action action, Selection selection)
    {
        public Operation
        {
            Objects.requireNonNull(operationId);
            Objects.requireNonNull(action);
            Objects.requireNonNull(selection);
        }
    }


    public record Reply(UUID operationId, ReplyKind kind, String detail)
    {
        public Reply
        {
            Objects.requireNonNull(operationId);
            Objects.requireNonNull(kind);
            detail = bounded(Objects.requireNonNull(detail));
        }
    }


    @FunctionalInterface
    public interface ControlPort
    {
        /** Nonblocking. RELEASED means the actual local intention was removed, not cancel requested. */
        void request(Operation operation, Consumer<Reply> completion);
    }


    public interface UiPort
    {
        boolean isUiThread();
        /** Enqueue asynchronously, never run inline; false means no runnable was accepted. */
        boolean execute(Runnable action);
    }


    @FunctionalInterface
    public interface View
    {
        /** UI thread only, nonblocking/non-reentrant. Image is borrowed; successful closeRequested render acknowledges disposal. */
        void render(Snapshot snapshot, BufferedImage image);
    }


    @FunctionalInterface
    interface ReaderFactory
    {
        ImageReader create(ImageInputStream input) throws IOException;
    }


    public static final class Context
    {
        //* === Atributos e Variáveis === *
        private final Selection selection;
        private final UUID epoch;
        private final long revision;



        //* === Construtores === *

        private Context(Selection selection, UUID epoch, long revision)
        {
            this.selection = selection;
            this.epoch = epoch;
            this.revision = revision;
        }



        //* === Getters === *

        public Selection selection() { return selection; }
        public UUID serverEpoch() { return epoch; }
        public long revision() { return revision; }
    }


    public record Snapshot(Phase phase, String detail, Map<UUID, StreamCatalog.Entry> catalog,
            Optional<Selection> selection, Optional<Selection> admitted, Optional<UUID> serverEpoch,
            long lastPresented, boolean decoding, int pendingFrames, int readyImages,
            boolean uiPending, boolean controlPending, boolean workerTerminated,
            boolean shutdownComplete, boolean closeRequested, boolean viewClosed, long accepted, long replaced, long invalid, long presented)
    {
        public Snapshot
        {
            catalog = Map.copyOf(catalog);
        }
    }


    private record FrameItem(Context context, FrameAssembler.Frame frame) { }
    private record Dimensions(int width, int height) { }


    private record ImageItem(Context context, long sequence, BufferedImage image, AtomicBoolean released)
    {
        ImageItem(Context context, long sequence, BufferedImage image)
        {
            this(context, sequence, image, new AtomicBoolean());
        }


        void release()
        {
            if(released.compareAndSet(false, true))
                image.flush();
        }
    }


    public static final class DecodeException extends IOException
    {
        DecodeException(String detail) { super(detail); }
        DecodeException(String detail, IOException cause) { super(detail, cause); }
    }



    //* === Métodos Públicos === *

    public static ControlPort unwired()
    {
        return (operation, completion) -> completion.accept(
                new Reply(operation.operationId(), ReplyKind.UNWIRED, "UNWIRED"));
    }


    public boolean publishCatalog(long revision, StreamCatalog.Snapshot value)
    {
        Objects.requireNonNull(value);
        synchronized(lock)
        {
            mutation();
            if(closing || failure != null || revision < 0 || revision <= catalogRevision)
                return false;
            catalogRevision = revision;
            catalog = value.entries();
            if(desired != null && !available(desired.streamId())
                    && (catalogPolicy == CatalogPolicy.REQUIRE_CATALOG || !current(context)))
            {
                unavailable = true;
                invalidate();
                detail = "CATALOG_UNAVAILABLE";
            }
            changed();
            return true;
        }
    }


    public boolean play(UUID streamId)
    {
        Objects.requireNonNull(streamId);
        synchronized(lock)
        {
            mutation();
            if(closing || failure != null || controlStopped)
                return false;
            if(desired != null && desired.streamId().equals(streamId))
                return true;
            if(!available(streamId))
                return false;
            if(generation == Long.MAX_VALUE)
            {
                fail(new IllegalStateException("Selection generation exhausted"));
                return false;
            }
            desired = new Selection(streamId, UUID.randomUUID(), ++generation);
            unavailable = false;
            invalidate();
            detail = "WAITING";
            changed();
        }
        driveControl();
        return true;
    }


    public void stop()
    {
        synchronized(lock)
        {
            mutation();
            if(closing)
                return;
            desired = null;
            unavailable = false;
            invalidate();
            detail = "STOP";
            changed();
        }
        driveControl();
    }


    /** Called only after authoritative forwarding confirmation for this admitted intention. */
    public Optional<Context> confirm(Selection selection, long revision, UUID epoch)
    {
        Objects.requireNonNull(selection);
        Objects.requireNonNull(epoch);
        synchronized(lock)
        {
            mutation();
            if(closing || failure != null
                    || catalogPolicy == CatalogPolicy.REQUIRE_CATALOG && unavailable && !available(selection.streamId())
                    || !selection.equals(admitted) || !selection.equals(desired)
                    || revision < 0 || revision <= contextRevision)
                return Optional.empty();
            invalidate();
            if(!epoch.equals(sequenceEpoch))
            {
                acceptedSequence = -1;
                presentedSequence = -1;
                sequenceEpoch = epoch;
            }
            contextRevision = revision;
            context = new Context(selection, epoch, revision);
            unavailable = false;
            detail = "WAITING_FRAME";
            changed();
            return Optional.of(context);
        }
    }


    public boolean revoke(Context expected)
    {
        synchronized(lock)
        {
            mutation();
            if(expected == null || expected != context)
                return false;
            invalidate();
            unavailable = true;
            detail = "CONTEXT_REVOKED";
            changed();
            return true;
        }
    }


    public boolean offer(Context expected, FrameAssembler.Frame frame)
    {
        synchronized(lock)
        {
            mutation();
            if(!current(expected) || frame == null || !expected.selection.streamId().equals(frame.streamId())
                    || !expected.epoch.equals(frame.serverEpoch()) || frame.frameSeq() <= acceptedSequence)
                return false;
            if(pending != null)
                replacedFrames = increment(replacedFrames);
            pending = new FrameItem(expected, frame);
            acceptedSequence = frame.frameSeq();
            acceptedFrames = increment(acceptedFrames);
            lock.notifyAll();
            return true;
        }
    }


    /** Trusted adapter notification: the borrowed control owner has physically removed all intentions. */
    public void controlStopped()
    {
        synchronized(lock)
        {
            mutation();
            controlStopped = true;
            desired = null;
            admitted = null;
            operation = null;
            releaseRefused = false;
            invalidate();
            unavailable = true;
            detail = "CONTROL_STOPPED";
            changed();
        }
    }


    public Snapshot snapshot()
    {
        synchronized(lock)
        {
            return snapshotLocked();
        }
    }


    public Optional<Throwable> failure()
    {
        synchronized(lock)
        {
            return Optional.ofNullable(failure);
        }
    }


    public Optional<Throwable> secondaryFailure()
    {
        synchronized(lock)
        {
            return Optional.ofNullable(secondaryFailure);
        }
    }


    public void requestClose()
    {
        synchronized(lock)
        {
            mutation();
            if(closing)
                return;
            closing = true;
            try
            {
                closeBegan = clock.getAsLong();
            }
            catch(RuntimeException | Error cause)
            {
                fail(cause);
            }
            desired = null;
            invalidate();
            detail = "CLOSE";
            if(worker == null && !decoding)
                terminated = true;
            changed();
        }
        driveControl();
    }


    /** A single global shutdown deadline; never wait on the UI or decode thread. */
    public boolean awaitTermination(Duration budget) throws InterruptedException
    {
        long callerBudget = positiveNanos(budget);
        if(ui.isUiThread() || Thread.currentThread() == worker)
            throw new IllegalStateException("Cannot await on UI/decode thread");
        long callerBegan = System.nanoTime();
        synchronized(lock)
        {
            if(!closing)
                return false;
            while(!resourcesReleased())
            {
                long remaining;
                try
                {
                    remaining = Math.min(left(shutdownNanos, closeBegan, clock.getAsLong()),
                            left(callerBudget, callerBegan, System.nanoTime()));
                }
                catch(RuntimeException | Error cause)
                {
                    fail(cause);
                    return false;
                }
                if(remaining == 0)
                {
                    fail(new IllegalStateException("Client physical shutdown deadline"));
                    return false;
                }
                lock.wait(remaining / 1_000_000L, (int) (remaining % 1_000_000L));
            }
        }
        if(worker != null && worker.isAlive())
        {
            long remaining;
            synchronized(lock)
            {
                remaining = Math.min(left(shutdownNanos, closeBegan, clock.getAsLong()),
                        left(callerBudget, callerBegan, System.nanoTime()));
            }
            if(remaining > 0)
                worker.join(remaining / 1_000_000L, (int) (remaining % 1_000_000L));
        }
        synchronized(lock)
        {
            if(!complete())
                fail(new IllegalStateException("Client worker still alive"));
            return complete();
        }
    }


    @Override
    public void close()
    {
        requestClose();
    }



    //* === Controlo === *

    private void driveControl()
    {
        Operation next;
        synchronized(lock)
        {
            if(operation != null || controlStopped || releaseRefused)
                return;
            if(admitted != null && (!admitted.equals(desired) || closing || failure != null))
                next = new Operation(UUID.randomUUID(), Action.RELEASE, admitted);
            else if(admitted == null && desired != null && !closing && failure == null)
                next = new Operation(UUID.randomUUID(), Action.SUBSCRIBE, desired);
            else
                return;
            operation = next;
            changed();
        }
        try
        {
            control.request(next, reply -> completed(next, reply));
        }
        catch(RuntimeException | Error cause)
        {
            synchronized(lock)
            {
                // A throwing adapter does not prove that the physical request never started.
                fail(cause);
                changed();
            }
        }
    }


    private void completed(Operation expected, Reply reply)
    {
        synchronized(lock)
        {
            if(operation != expected)
                return;
            mutation();
            if(reply == null || !expected.operationId().equals(reply.operationId())
                    || expected.action() == Action.SUBSCRIBE && reply.kind() == ReplyKind.RELEASED
                    || expected.action() == Action.RELEASE && reply.kind() == ReplyKind.ADMITTED)
            {
                fail(new IllegalStateException("Invalid control correlation/result"));
                changed();
                return;
            }
            operation = null;
            if(expected.action() == Action.SUBSCRIBE)
            {
                if(reply.kind() == ReplyKind.ADMITTED)
                {
                    admitted = expected.selection();
                    contextRevision = -1;
                    if(!expected.selection().streamId().equals(sequenceStream))
                    {
                        acceptedSequence = -1;
                        presentedSequence = -1;
                        sequenceEpoch = null;
                        sequenceStream = expected.selection().streamId();
                    }
                    detail = "WAITING_CONFIRMATION";
                }
                else if(expected.selection().equals(desired))
                {
                    desired = null;
                    unavailable = true;
                    detail = reply.kind() == ReplyKind.UNWIRED ? "UNWIRED" : bounded(reply.detail());
                }
            }
            else if(reply.kind() == ReplyKind.RELEASED)
            {
                admitted = null;
                releaseRefused = false;
            }
            else
            {
                releaseRefused = true;
                fail(new IllegalStateException("Local intention release not confirmed: " + reply.kind()));
            }
            changed();
        }
        driveControl();
    }



    //* === Imagem e EDT === *

    private void workLoop()
    {
        try
        {
            while(true)
            {
                synchronized(lock)
                {
                    while(!closing && failure == null && (pending == null || rendering))
                    {
                        lock.wait();
                    }
                    if(closing || failure != null)
                        return;
                }
                decodeOne();
            }
        }
        catch(InterruptedException cause)
        {
            synchronized(lock)
            {
                if(!closing)
                    fail(cause);
            }
            Thread.currentThread().interrupt();
        }
        finally
        {
            synchronized(lock)
            {
                terminated = true;
                changed();
            }
            driveControl();
        }
    }


    /** Deterministic owner seam: normal callers use the single owned worker. */
    boolean decodeOne()
    {
        FrameItem item;
        synchronized(lock)
        {
            if(worker != null && Thread.currentThread() != worker)
                throw new IllegalStateException("Decode belongs to worker");
            if(decoding || rendering || pending == null || closing || failure != null)
                return false;
            item = pending;
            pending = null;
            if(!current(item.context()))
                return false;
            decoding = true;
        }
        BufferedImage image = null;
        Throwable problem = null;
        AtomicReference<Throwable> cleanupFailure = new AtomicReference<>();
        try
        {
            image = decodeJpeg(item.frame().bytes(), readers, cleanupFailure);
        }
        catch(IOException | RuntimeException | Error cause)
        {
            problem = cause;
        }
        synchronized(lock)
        {
            if(problem instanceof DecodeException && cleanupFailure.get() == null)
            {
                invalidFrames = increment(invalidFrames);
                detail = "INVALID_JPEG";
            }
            else if(problem != null)
                fail(problem);
            if(cleanupFailure.get() != null)
                fail(cleanupFailure.get());
            if(image != null)
            {
                ImageItem candidate = new ImageItem(item.context(), item.frame().frameSeq(), image);
                if(current(item.context()) && candidate.sequence() > presentedSequence)
                {
                    release(ready);
                    if(current(item.context()))
                        ready = candidate;
                    else
                        release(candidate);
                }
                else
                    release(candidate);
            }
            decoding = false;
            if(worker == null && closing)
                terminated = true;
            changed();
        }
        driveControl();
        return true;
    }


    private void drainUi()
    {
        synchronized(lock)
        {
            if(schedulingUi || !ui.isUiThread())
            {
                fail(new IllegalStateException("UI dispatch must be asynchronous and on UI thread"));
                uiQueued = false;
                lock.notifyAll();
                return;
            }
            uiDirty = false;
            rendering = true;
            ImageItem previous = displayed;
            if(displayed != null && !current(displayed.context()))
                displayed = null;
            if(ready != null)
            {
                ImageItem next = ready;
                ready = null;
                if(current(next.context()) && next.sequence() > presentedSequence)
                    displayed = next;
                else
                    release(next);
            }
            try
            {
                view.render(snapshotLocked(), displayed == null ? null : displayed.image());
                if(closing)
                    viewClosed = true;
                if(displayed != null && displayed != previous && current(displayed.context()))
                {
                    presentedSequence = displayed.sequence();
                    presentedFrames = increment(presentedFrames);
                }
            }
            catch(RuntimeException | Error cause)
            {
                fail(cause);
                release(displayed);
                displayed = null;
            }
            finally
            {
                if(previous != displayed)
                    release(previous);
                rendering = false;
                uiQueued = false;
                lock.notifyAll();
            }
            if(uiDirty)
                changed();
        }
        driveControl();
    }



    //* === Auxiliar === *

    private boolean available(UUID streamId)
    {
        var entry = catalog.get(streamId);
        return entry != null && entry.metric().isPresent();
    }


    private boolean current(Context expected)
    {
        return expected != null && expected == context && !closing && failure == null
                && !unavailable && expected.selection.equals(desired) && expected.selection.equals(admitted);
    }


    private void invalidate()
    {
        context = null;
        pending = null;
        release(ready);
        ready = null;
    }


    private void mutation()
    {
        if(rendering)
        {
            IllegalStateException cause = new IllegalStateException("Reentrant view mutation");
            fail(cause);
            throw cause;
        }
    }


    private void changed()
    {
        lock.notifyAll();
        uiDirty = true;
        if(uiQueued)
            return;
        uiQueued = true;
        schedulingUi = true;
        try
        {
            if(ui.execute(this::drainUi))
                return;
            fail(new IllegalStateException("UI rejected dispatch"));
        }
        catch(RuntimeException | Error cause)
        {
            fail(cause);
        }
        finally
        {
            schedulingUi = false;
        }
        uiQueued = false;
    }


    private void fail(Throwable cause)
    {
        if(failure == null)
        {
            failure = cause;
            desired = null;
            context = null;
            pending = null;
            release(ready);
            ready = null;
        }
        else if(cause != failure && secondaryFailure == null)
            secondaryFailure = cause;
    }


    private void release(ImageItem item)
    {
        if(item == null)
            return;
        try
        {
            item.release();
        }
        catch(RuntimeException | Error cause)
        {
            fail(cause);
        }
    }


    private boolean complete()
    {
        return resourcesReleased() && (worker == null || !worker.isAlive());
    }


    private boolean resourcesReleased()
    {
        return closing && viewClosed && terminated && !decoding && operation == null && admitted == null
                && pending == null && ready == null && displayed == null && !uiQueued && !rendering;
    }


    private Snapshot snapshotLocked()
    {
        Phase phase;
        if(failure != null)
            phase = Phase.FAILED;
        else if(closing)
            phase = complete() ? Phase.CLOSED : Phase.STOPPING;
        else if(admitted != null && !admitted.equals(desired) || operation != null && operation.action() == Action.RELEASE)
            phase = Phase.STOPPING;
        else if(unavailable)
            phase = Phase.UNAVAILABLE;
        else if(desired == null)
            phase = Phase.IDLE;
        else if(displayed != null && current(displayed.context()))
            phase = Phase.PLAYING;
        else
            phase = Phase.WAITING;
        return new Snapshot(phase, detail, catalog, Optional.ofNullable(desired), Optional.ofNullable(admitted),
                Optional.ofNullable(context).map(Context::serverEpoch), presentedSequence, decoding,
                pending == null ? 0 : 1, ready == null ? 0 : 1, uiQueued, operation != null,
                terminated, complete(), closing, viewClosed, acceptedFrames, replacedFrames, invalidFrames, presentedFrames);
    }


    private static long increment(long value)
    {
        return value == Long.MAX_VALUE ? value : value + 1;
    }


    private static String bounded(String value)
    {
        return value.length() <= 256 ? value : value.substring(0, 256);
    }


    private static long positiveNanos(Duration duration)
    {
        Objects.requireNonNull(duration);
        try
        {
            long value = duration.toNanos();
            if(value < 1)
                throw new IllegalArgumentException("Positive budget required");
            return value;
        }
        catch(ArithmeticException cause)
        {
            throw new IllegalArgumentException("Budget too large", cause);
        }
    }


    private static long left(long budget, long began, long now)
    {
        long elapsed = now - began;
        if(elapsed < 0)
            throw new IllegalStateException("Regressing clock");
        return elapsed >= budget ? 0 : budget - elapsed;
    }



    //* === Descodificação JPEG === *

    private static ImageReader jpegReader(ImageInputStream input) throws IOException
    {
        Iterator<ImageReader> providers = ImageIO.getImageReadersByFormatName("JPEG");
        if(!providers.hasNext())
            throw new DecodeException("NO_JPEG_PROVIDER");
        return providers.next();
    }


    static BufferedImage decodeJpeg(byte[] bytes, ReaderFactory factory) throws IOException
    {
        return decodeJpeg(bytes, factory, new AtomicReference<>());
    }


    private static BufferedImage decodeJpeg(byte[] bytes, ReaderFactory factory,
            AtomicReference<Throwable> cleanupFailure) throws IOException
    {
        Dimensions dimensions = scan(bytes);
        ByteArrayInputStream input = new ByteArrayInputStream(bytes);
        ImageInputStream cache = null;
        ImageReader reader = null;
        BufferedImage destination = null;
        BufferedImage returned = null;
        Throwable primary = null;
        try
        {
            cache = new MemoryCacheImageInputStream(input);
            reader = factory.create(cache);
            if(reader == null)
                throw new IllegalStateException("JPEG reader is null");
            reader.setInput(cache, true, true);
            if(!"JPEG".equalsIgnoreCase(reader.getFormatName()))
                throw new IllegalStateException("Expected JPEG reader");
            validateDimensions(reader.getWidth(0), reader.getHeight(0));
            if(reader.getWidth(0) != dimensions.width() || reader.getHeight(0) != dimensions.height())
                throw new DecodeException("DECODER_DIMENSIONS_DIFFER");
            int type = destinationType(reader, dimensions);
            destination = new BufferedImage(dimensions.width(), dimensions.height(), type);
            ImageReadParam param = Objects.requireNonNull(reader.getDefaultReadParam());
            param.setSourceRegion(null);
            param.setSourceSubsampling(1, 1, 0, 0);
            param.setSourceBands(null);
            param.setDestinationBands(null);
            param.setDestinationOffset(new Point(0, 0));
            param.setSourceProgressivePasses(0, Integer.MAX_VALUE);
            param.setDestination(destination);
            AtomicBoolean warned = new AtomicBoolean();
            reader.addIIOReadWarningListener((ignored, warning) -> warned.set(true));
            returned = reader.read(0, param);
            if(returned != destination)
                throw new IllegalStateException("JPEG reader did not return supplied destination");
            if(warned.get())
                throw new DecodeException("JPEG_WARNING");
        }
        catch(IOException cause)
        {
            primary = cause instanceof DecodeException ? cause : new DecodeException("JPEG_READ", cause);
        }
        catch(RuntimeException | Error cause)
        {
            primary = cause;
        }
        if(reader != null)
        {
            try
            {
                reader.dispose();
            }
            catch(RuntimeException | Error cause)
            {
                primary = mergeCleanup(primary, cause, cleanupFailure);
            }
        }
        if(cache != null)
        {
            try
            {
                cache.close();
            }
            catch(IOException | RuntimeException | Error cause)
            {
                primary = mergeCleanup(primary, cause, cleanupFailure);
            }
        }
        try
        {
            input.close();
        }
        catch(IOException cause)
        {
            primary = mergeCleanup(primary, cause, cleanupFailure);
        }
        if(returned != null && returned != destination)
        {
            try
            {
                returned.flush();
            }
            catch(RuntimeException | Error cause)
            {
                primary = mergeCleanup(primary, cause, cleanupFailure);
            }
        }
        if(primary != null)
        {
            if(destination != null)
            {
                try
                {
                    destination.flush();
                }
                catch(RuntimeException | Error cause)
                {
                    mergeCleanup(primary, cause, cleanupFailure);
                }
            }
            if(primary instanceof IOException checked)
                throw checked;
            if(primary instanceof RuntimeException unchecked)
                throw unchecked;
            throw (Error) primary;
        }
        return destination;
    }


    private static Throwable merge(Throwable primary, Throwable secondary)
    {
        if(primary == null)
            return secondary;
        if(primary != secondary && primary.getSuppressed().length == 0 && secondary.getCause() != primary)
            primary.addSuppressed(secondary);
        return primary;
    }


    private static Throwable mergeCleanup(Throwable primary, Throwable secondary,
            AtomicReference<Throwable> cleanupFailure)
    {
        Throwable recorded = cleanupFailure.get();
        if(recorded == null || recorded == primary)
            cleanupFailure.set(secondary);
        return merge(primary, secondary);
    }


    private static int destinationType(ImageReader reader, Dimensions dimensions) throws IOException
    {
        Iterator<ImageTypeSpecifier> types = Objects.requireNonNull(reader.getImageTypes(0));
        for(int count = 0; count < 16 && types.hasNext(); count++)
        {
            ImageTypeSpecifier offered = Objects.requireNonNull(types.next());
            int type = offered.getBufferedImageType();
            int bytesPerPixel = switch(type)
            {
                case BufferedImage.TYPE_BYTE_GRAY -> 1;
                case BufferedImage.TYPE_3BYTE_BGR -> 3;
                case BufferedImage.TYPE_INT_RGB -> 4;
                default -> 0;
            };
            if(bytesPerPixel > 0 && ImageTypeSpecifier.createFromBufferedImageType(type).equals(offered)
                    && (long) dimensions.width() * dimensions.height() * bytesPerPixel <= MAX_RASTER_BYTES)
                return type;
        }
        throw new DecodeException("DESTINATION_TYPE_OR_RASTER");
    }


    private static void validateDimensions(int width, int height) throws DecodeException
    {
        if(width < 1 || height < 1 || width > MAX_DIMENSION || height > MAX_DIMENSION
                || (long) width * height > MAX_PIXELS)
            throw new DecodeException("IMAGE_LIMIT");
    }


    private static Dimensions scan(byte[] bytes) throws DecodeException
    {
        if(bytes == null || bytes.length < 4 || bytes.length > StreamPacket.MAX_FRAME_BYTES
                || u(bytes, 0) != 255 || u(bytes, 1) != 216)
            throw new DecodeException("JPEG_BOUNDARY");
        int cursor = 2;
        boolean entropy = false;
        boolean scan = false;
        Dimensions dimensions = null;
        while(cursor < bytes.length)
        {
            if(entropy)
            {
                while(cursor < bytes.length && u(bytes, cursor) != 255)
                {
                    cursor++;
                }
            }
            if(cursor >= bytes.length || u(bytes, cursor++) != 255)
                throw new DecodeException("EXPECTED_MARKER");
            while(cursor < bytes.length && u(bytes, cursor) == 255)
            {
                cursor++;
            }
            if(cursor >= bytes.length)
                throw new DecodeException("TRUNCATED_MARKER");
            int marker = u(bytes, cursor++);
            if(entropy && (marker == 0 || marker >= 208 && marker <= 215 || marker == 1))
                continue;
            entropy = false;
            if(marker == 217)
            {
                if(dimensions == null || !scan || cursor != bytes.length)
                    throw new DecodeException("EOI_BOUNDARY");
                return dimensions;
            }
            if(marker == 1)
                continue;
            boolean segment = marker >= 192 && marker <= 207 && marker != 200
                    || marker >= 218 && marker <= 223 || marker >= 224 && marker <= 239 || marker == 254;
            if(!segment || cursor + 2 > bytes.length)
                throw new DecodeException("INVALID_MARKER");
            int length = u(bytes, cursor) * 256 + u(bytes, cursor + 1);
            if(length < 2 || length > bytes.length - cursor)
                throw new DecodeException("SEGMENT_LENGTH");
            if(marker >= 192 && marker <= 207 && marker != 196 && marker != 200 && marker != 204)
            {
                if(length < 8 || u(bytes, cursor + 2) != 8 || u(bytes, cursor + 7) < 1
                        || u(bytes, cursor + 7) > 4 || length != 8 + 3 * u(bytes, cursor + 7))
                    throw new DecodeException("SOF_HEADER");
                Dimensions found = new Dimensions(u(bytes, cursor + 5) * 256 + u(bytes, cursor + 6),
                        u(bytes, cursor + 3) * 256 + u(bytes, cursor + 4));
                validateDimensions(found.width(), found.height());
                if(dimensions != null && !dimensions.equals(found))
                    throw new DecodeException("INCONSISTENT_SOF");
                dimensions = found;
            }
            if(marker == 218)
            {
                if(dimensions == null || length < 6 || u(bytes, cursor + 2) < 1
                        || u(bytes, cursor + 2) > 4 || length != 6 + 2 * u(bytes, cursor + 2))
                    throw new DecodeException("SOS_HEADER");
                scan = true;
                entropy = true;
            }
            cursor += length;
        }
        throw new DecodeException("MISSING_EOI");
    }


    private static int u(byte[] bytes, int index)
    {
        return bytes[index] & 255;
    }
}
