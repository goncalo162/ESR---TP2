import pt.uminho.esr.ott.client.FrameAssembler;
import pt.uminho.esr.ott.client.FrameAssembler.*;
import pt.uminho.esr.ott.streaming.StreamPacket;
import java.time.Duration;
import java.util.*;
import java.util.function.*;
import java.nio.file.*;
import java.net.URI;
import java.security.MessageDigest;
import java.util.concurrent.atomic.AtomicReference;

class Scenario implements AutoCloseable
{
    static class ManualClock implements LongSupplier
    {
        long now;
        int reads;

        public long getAsLong()
        {
            reads++;
            return now;
        }
    }

    static final UUID STREAM = new UUID(0, 1);
    static final UUID EPOCH = new UUID(0, 10);
    static final UUID NEXT_EPOCH = new UUID(0, 11);
    static final long D = 250_000_000L;
    final ManualClock clock = new ManualClock();
    final List<Frame> offered = new ArrayList<>();
    final FrameAssembler assembler;
    ContextHandle handle;
    UUID epoch = EPOCH;
    Function<Frame, OfferResult> onOffer = frame -> OfferResult.ADMITTED;

    Scenario(int capacity)
    {
        assembler = new FrameAssembler(STREAM, new Limits(capacity, Duration.ofMillis(250)), clock, frame ->
        {
            offered.add(frame);
            return onOffer.apply(frame);
        });
        handle = assembler.installContext(0, epoch).handle().orElseThrow();
    }

    static void ensure(boolean condition, String detail)
    {
        if(!condition)
            throw new AssertionError(detail);
    }

    static byte[] bytes(int length)
    {
        byte[] data = new byte[length];
        for(int i = 0; i < length; i++)
        {
            data[i] = (byte) (i * 17 + 3);
        }
        return data;
    }

    StreamPacket packet(long sequence, byte[] bytes, int index)
    {
        int start = index * 1136;
        byte[] payload = Arrays.copyOfRange(bytes, start, Math.min(bytes.length, start + 1136));
        return new StreamPacket(STREAM, epoch, sequence, 0, bytes.length,
                index, (bytes.length + 1135) / 1136, payload);
    }

    StepResult put(long sequence, byte[] bytes, int index)
    {
        return assembler.accept(handle, packet(sequence, bytes, index));
    }

    StepResult tick()
    {
        return assembler.advanceTime(handle);
    }

    void install(long revision, UUID replacement)
    {
        ContextChange change = assembler.installContext(revision, replacement);
        ensure(change.status() == ContextStatus.INSTALLED, "context was not installed");
        handle = change.handle().orElseThrow();
        epoch = replacement;
    }

    long count(Reason reason)
    {
        return assembler.snapshot().metrics().reasons().get(reason);
    }

    List<Long> pending()
    {
        return assembler.snapshot().frames().stream().map(AssemblyView::sequence).toList();
    }

    List<Long> offeredSequences()
    {
        return offered.stream().map(Frame::frameSeq).toList();
    }

    static String hash(byte[] bytes) throws Exception
    {
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(bytes));
    }

    static void origin(String expectedUri) throws Exception
    {
        Path actual = Paths.get(FrameAssembler.class.getProtectionDomain().getCodeSource().getLocation().toURI()).toRealPath();
        Path expected = Paths.get(URI.create(expectedUri)).toRealPath();
        ensure(actual.equals(expected), "assembler was not loaded from the fixed JAR: " + actual);
        System.out.println("FA_JAR_ORIGIN_OK path=" + actual);
    }

    public void close()
    {
        assembler.close();
        ensure(assembler.snapshot().assemblies() == 0, "close left assemblies");
        ensure(assembler.snapshot().reservedBytes() == 0, "close left payload reservations");
        ensure(assembler.nextDeadline().isEmpty(), "close left a deadline");
    }
}
