package pt.uminho.esr.ott.integration;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.Timeout;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;
import java.awt.image.BufferedImage;
import java.io.ByteArrayOutputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicLong;
import java.util.concurrent.atomic.AtomicReference;
import javax.imageio.ImageIO;
import pt.uminho.esr.ott.overlay.OverlayNode;
import pt.uminho.esr.ott.routing.Route;
import pt.uminho.esr.ott.routing.RoutingService;
import pt.uminho.esr.ott.server.StreamingServer;
import pt.uminho.esr.ott.server.VideoSource;

@Timeout(10)
class SourceLoopLifecycleTest
{
    @Test
    void I24_loopEofMustNotPreventCleanupOfTheReplacementHandle(@TempDir Path directory) throws Exception
    {
        var image = new BufferedImage(16, 16, BufferedImage.TYPE_INT_RGB);
        var bytes = new ByteArrayOutputStream();
        assertTrue(ImageIO.write(image, "JPEG", bytes));
        image.flush();
        var file = new ByteArrayOutputStream();
        file.write(String.format("%05d", bytes.size()).getBytes(StandardCharsets.US_ASCII));
        file.write(bytes.toByteArray());
        Path media = directory.resolve("one.Mjpeg");
        Files.write(media, file.toByteArray());
        UUID stream = UUID.randomUUID();
        UUID epoch = UUID.randomUUID();
        UUID token = UUID.randomUUID();
        var clock = new AtomicLong();
        var emitted = new AtomicInteger();
        List<StreamingServer.SourceHandle> handles = new CopyOnWriteArrayList<>();
        List<String> closes = new CopyOnWriteArrayList<>();
        var ownerThread = new AtomicReference<Thread>();
        var executor = Executors.newSingleThreadExecutor(action ->
        {
            var thread = new Thread(action, "controlled-source-owner");
            ownerThread.set(thread);
            thread.setDaemon(true);
            return thread;
        });
        StreamingServer.SourceOpener opener = plan ->
        {
            var delegate = StreamingServer.SourceHandle.open(plan);
            var handle = new StreamingServer.SourceHandle()
            {
                public Optional<VideoSource.Frame> nextFrame() throws VideoSource.SourceException
                {
                    return delegate.nextFrame();
                }
                public VideoSource.State state()
                {
                    return delegate.state();
                }
                public void close() throws VideoSource.SourceException
                {
                    var before = state();
                    delegate.close();
                    closes.add(before + "->" + state());
                }
            };
            handles.add(handle);
            return handle;
        };
        var plan = new StreamingServer.SourcePlan(directory, media, stream, "S", 10, true, 99999);
        var prepared = StreamingServer.prepare(List.of(plan), opener, new AtomicBoolean(), clock::get);
        var server = new StreamingServer(prepared, emission ->
        {
            emitted.incrementAndGet();
            return StreamingServer.FrameAdmission.ADMITTED;
        }, cause -> fail(cause), clock::get);
        try
        {
            var confirmation = new Route.Confirmation(stream, "S", epoch, true, Optional.empty(),
                    List.of("S"), Map.of(), Set.of(token), Optional.empty(), 1);
            var access = new RoutingService.LocalSourceAccess()
            {
                public UUID serverEpoch()
                {
                    return epoch;
                }
                public RoutingService.SourceDemand observeOnOwner(UUID id)
                {
                    return new RoutingService.SourceDemand(id, epoch, clock.get(), 1, true, Optional.of(confirmation));
                }
                public RoutingService.AvailabilityOutcome setAvailableOnOwner(UUID id, UUID expected, boolean available)
                {
                    return RoutingService.AvailabilityOutcome.APPLIED;
                }
            };
            var owner = new OverlayNode.OwnerAccess()
            {
                public boolean isOwnerThread()
                {
                    return Thread.currentThread() == ownerThread.get();
                }
                public boolean offer(Runnable action)
                {
                    executor.execute(action); return true;
                }
                public void fail(Throwable cause)
                {
                    org.junit.jupiter.api.Assertions.fail(cause);
                }
            };
            executor.submit(() -> server.localSourceBinding().bindOnOwner(access, owner)).get(2, TimeUnit.SECONDS);
            await(() -> emitted.get() >= 1);
            clock.set(Duration.ofMillis(100).toNanos());
            await(() -> emitted.get() >= 2 && handles.size() == 2);
            assertEquals(VideoSource.State.END, handles.getFirst().state());
            assertTrue(closes.contains("END->END"), closes.toString());
            var budget = StreamingServer.ShutdownBudget.start(clock.get(), Duration.ofSeconds(2));
            server.requestShutdown(budget);
            var status = server.awaitTermination(budget);
            System.out.println("SOURCE_LOOP_DIAGNOSTIC emitted=" + emitted + " handles=" + handles.size()
                    + " first=" + handles.getFirst().state() + " replacement=" + handles.getLast().state()
                    + " closes=" + closes + " status=" + status);
            assertTrue(status.complete(), "EOF closed its input; replacement handle must still be closed: " + status);
            assertEquals(VideoSource.State.CLOSED, handles.getLast().state());
        }
        finally
        {
            server.close();
            for(var handle : handles)
            {
                handle.close();
            }
            prepared.close();
            executor.shutdown();
            assertTrue(executor.awaitTermination(2, TimeUnit.SECONDS));
        }
    }

    private static void await(java.util.function.BooleanSupplier condition) throws Exception
    {
        long began = System.nanoTime();
        while(!condition.getAsBoolean())
        {
            assertTrue(System.nanoTime() - began < Duration.ofSeconds(3).toNanos(), "Controlled source did not advance");
            Thread.sleep(2);
        }
    }
}
