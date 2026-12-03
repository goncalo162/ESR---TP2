package pt.uminho.esr.ott.integration;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.Timeout;
import static org.junit.jupiter.api.Assertions.*;
import java.awt.image.BufferedImage;
import java.io.BufferedReader;
import java.io.ByteArrayOutputStream;
import java.io.InputStreamReader;
import java.io.OutputStreamWriter;
import java.io.PrintWriter;
import java.net.DatagramSocket;
import java.net.ServerSocket;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.time.Duration;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.HexFormat;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.TimeUnit;
import java.util.function.Predicate;
import java.util.regex.Pattern;
import javax.imageio.ImageIO;
import pt.uminho.esr.ott.app.OttApplication;

@Timeout(120)
class MultiStreamIntegrationTest
{
    //* === Oraculos === *
    @Test
    void I17_I19_I20_I24_realProcessesFourStreamsSelectionStopAndCleanup() throws Exception
    {
        try(var bench = new Bench(false))
        {
            bench.start();
            for(int i = 1; i <= 4; i++)
            {
                var client = bench.nodes.get("C" + i);
                for(int stream = 1; stream <= 4; stream++)
                {
                    String id = uuid(stream);
                    client.query("catalog", line -> line.startsWith("CATALOG_STREAM stream=" + id), Duration.ofSeconds(25));
                }
            }
            bench.play("C1", 1);
            bench.play("C2", 1);
            bench.play("C3", 3);
            bench.play("C4", 4);
            String first = bench.video("C1", 1);
            String shared = bench.video("C2", 1);
            assertEquals(field(first, "epoch"), field(shared, "epoch"));
            assertEquals(bench.hashes.get(1), field(first, "lastFrameSha256"));
            long before = Long.parseLong(field(shared, "frames"));
            bench.nodes.get("C1").send("stop");
            bench.nodes.get("C1").query("video", line -> line.contains("phase=IDLE"), Duration.ofSeconds(5));
            bench.nodes.get("C2").query("video", line -> line.contains("phase=PLAYING")
                    && Long.parseLong(field(line, "frames")) > before, Duration.ofSeconds(5));
            bench.nodes.get("C2").send("stop");
            bench.nodes.get("C2").query("video", line -> line.contains("phase=IDLE"), Duration.ofSeconds(5));
            bench.play("C1", 1);
            bench.play("C2", 2);
            Set<String> epochs = new HashSet<>();
            for(int i = 1; i <= 4; i++)
            {
                String value = bench.video("C" + i, i);
                assertEquals(uuid(i), field(value, "selection"));
                assertEquals(bench.hashes.get(i), field(value, "lastFrameSha256"));
                assertFalse(field(value, "epoch").equals("NONE"));
                epochs.add(field(value, "epoch"));
            }
            assertEquals(2, epochs.size(), "Two origins must have independent server epochs");
            bench.stopAll();
            assertTrue(bench.nodes.values().stream().allMatch(node -> !node.process.isAlive()));
        }
    }



    @Test
    void I21_I22_realRelayDeathsRecoverVideoDirectlyWithoutBootstrapOrNewPlay() throws Exception
    {
        try(var bench = new Bench(true))
        {
            bench.start();
            bench.nodes.get("C1").query("catalog", line -> line.startsWith("CATALOG_STREAM stream=" + uuid(1)), Duration.ofSeconds(25));
            bench.nodes.get("C2").query("catalog", line -> line.startsWith("CATALOG_STREAM stream=" + uuid(3)), Duration.ofSeconds(25));
            for(String client : List.of("C1", "C2"))
            {
                for(String relay : client.equals("C1") ? List.of("R1", "R2") : List.of("R3", "R4"))
                {
                    bench.nodes.get(client).query("neighbors", line -> line.startsWith("NEIGHBOR node=" + relay + " state=ACTIVE"), Duration.ofSeconds(15));
                }
            }
            bench.play("C1", 1);
            bench.play("C2", 3);
            String first = bench.video("C1", 1);
            String second = bench.video("C2", 3);
            bench.nodes.get("B").finish();
            int firstCursor = bench.nodes.get("C1").lines.size();
            int secondCursor = bench.nodes.get("C2").lines.size();
            bench.nodes.get("R1").kill();
            bench.nodes.get("R3").kill();
            long learningBegan = System.nanoTime();
            while(!acceptedAfterLoss(bench.nodes.get("C1").lines, firstCursor, "C1", "R1", "R2", "S1")
                    || !acceptedAfterLoss(bench.nodes.get("C2").lines, secondCursor, "C2", "R3", "R4", "S2"))
            {
                assertTrue(System.nanoTime() - learningBegan < Duration.ofSeconds(15).toNanos(),
                        () -> "No correlated candidate acceptance between relay deaths: "
                                + bench.nodes.get("C1").lines + " / " + bench.nodes.get("C2").lines);
                assertTrue(bench.nodes.get("C1").process.isAlive());
                assertTrue(bench.nodes.get("C2").process.isAlive());
                Thread.sleep(20);
            }
            bench.video("C1", 1);
            bench.video("C2", 3);
            bench.nodes.get("R2").kill();
            bench.nodes.get("R4").kill();
            bench.nodes.get("C1").query("neighbors", line -> line.startsWith("NEIGHBOR node=S1 state=ACTIVE"), Duration.ofSeconds(30));
            bench.nodes.get("C2").query("neighbors", line -> line.startsWith("NEIGHBOR node=S2 state=ACTIVE"), Duration.ofSeconds(30));
            String recoveredFirst = bench.video("C1", 1);
            String recoveredSecond = bench.video("C2", 3);
            assertEquals(field(first, "epoch"), field(recoveredFirst, "epoch"));
            assertEquals(field(second, "epoch"), field(recoveredSecond, "epoch"));
            assertTrue(Long.parseLong(field(recoveredFirst, "frames")) > Long.parseLong(field(first, "frames")));
            assertTrue(Long.parseLong(field(recoveredSecond, "frames")) > Long.parseLong(field(second, "frames")));
            for(String client : List.of("C1", "C2"))
            {
                assertEquals(1, bench.nodes.get(client).lines.stream()
                        .filter(line -> line.startsWith("PLAY ") && line.endsWith("requested=true")).count());
            }
            assertFalse(bench.nodes.get("B").process.isAlive());
            bench.stopAll();
        }
    }



    //* === Auxiliar === *

    private static final Pattern ACCEPTED = Pattern.compile(
            "DiscoveryAccepted\\[source=SourceKey\\[nodeId=([A-Za-z0-9_-]{1,32}), instanceId=([0-9a-f-]{36}), "
                    + "connectionId=([0-9a-f-]{36}), helloRequestId=([0-9a-f-]{36})\\], queryId=([0-9a-f-]{36}), "
                    + "lostConnectionId=([0-9a-f-]{36}), lossAtNanos=(-?[0-9]+), queryStartedNanos=(-?[0-9]+), "
                    + "learnedNanos=(-?[0-9]+), generation=([0-9]+), availableCandidateIds=\\[([^\\]]*)\\]\\]");


    private static boolean acceptedAfterLoss(List<String> lines, int cursor, String node,
            String lost, String survivor, String target)
    {
        var snapshot = List.copyOf(lines);
        for(int i = cursor; i < snapshot.size(); i++)
        {
            String line = snapshot.get(i);
            if(!line.startsWith("EVENT node=" + node + " instance="))
                continue;
            var event = ACCEPTED.matcher(line);
            if(!event.find() || !event.group(1).equals(survivor)
                    || !List.of(event.group(11).split(", ")).contains(target))
                continue;
            long lossAt = Long.parseLong(event.group(7));
            long started = Long.parseLong(event.group(8));
            long learned = Long.parseLong(event.group(9));
            if(started - lossAt <= 0 || learned - started < 0 || learned - started >= 2_000_000_000L
                    || Long.parseLong(event.group(10)) <= 0)
                continue;
            String prefix = line.substring(0, line.indexOf("DiscoveryAccepted["));
            String sourceSession = "NeighborUp[session=Session[nodeId=" + survivor + ", instanceId="
                    + event.group(2) + ", connectionId=" + event.group(3) + ",";
            String lostConnection = "connectionId=" + event.group(6) + ",";
            boolean sourceSeen = false, lossSeen = false;
            for(int j = 0; j < i; j++)
            {
                String previous = snapshot.get(j);
                if(previous.startsWith(prefix + sourceSession))
                    sourceSeen = true;
                if(j >= cursor && previous.startsWith(prefix + "NeighborDown[session=Session[nodeId=" + lost + ",")
                        && previous.contains(lostConnection))
                    lossSeen = true;
            }
            if(sourceSeen && lossSeen)
                return true;
        }
        return false;
    }


    @Test
    void M22_missingEmptyStaleOrUncorrelatedAcceptanceCannotAdvanceRelayDeath()
    {
        String instance = "00000000-0000-4000-8000-000000000001";
        String connection = "00000000-0000-4000-8000-000000000002";
        String lost = "00000000-0000-4000-8000-000000000003";
        String prefix = "EVENT node=C1 instance=" + instance + " ";
        String up = prefix + "NeighborUp[session=Session[nodeId=R2, instanceId=" + instance
                + ", connectionId=" + connection + ", endpoint=...]]";
        String down = prefix + "NeighborDown[session=Session[nodeId=R1, instanceId=" + instance
                + ", connectionId=" + lost + ", endpoint=...], reason=TRANSPORT]";
        String accepted = prefix + "DiscoveryAccepted[source=SourceKey[nodeId=R2, instanceId=" + instance
                + ", connectionId=" + connection + ", helloRequestId=" + instance + "], queryId=" + connection
                + ", lostConnectionId=" + lost + ", lossAtNanos=1, queryStartedNanos=2, learnedNanos=3, "
                + "generation=1, availableCandidateIds=[S1]]";
        assertFalse(acceptedAfterLoss(List.of(up, down), 1, "C1", "R1", "R2", "S1"));
        assertFalse(acceptedAfterLoss(List.of(up, down, accepted.replace("[S1]", "[]")), 1, "C1", "R1", "R2", "S1"));
        assertFalse(acceptedAfterLoss(List.of(up, down, accepted), 3, "C1", "R1", "R2", "S1"));
        assertFalse(acceptedAfterLoss(List.of(up, accepted), 1, "C1", "R1", "R2", "S1"));
        assertFalse(acceptedAfterLoss(List.of(up, down, accepted.replace("queryStartedNanos=2", "queryStartedNanos=1")), 1,
                "C1", "R1", "R2", "S1"));
        assertFalse(acceptedAfterLoss(List.of(up, down, accepted.replace("lostConnectionId=" + lost, "lostConnectionId=" + instance)), 1,
                "C1", "R1", "R2", "S1"));
        assertFalse(acceptedAfterLoss(List.of(up, down, accepted), 1, "C1", "R1", "R3", "S1"));
        assertTrue(acceptedAfterLoss(List.of(up, down, accepted), 1, "C1", "R1", "R2", "S1"));
    }

    private static String uuid(int index)
    {
        return "00000000-0000-4000-8000-" + String.format("%012d", index);
    }


    private static String field(String line, String key)
    {
        String prefix = key + "=";
        for(String word : line.split(" "))
        {
            if(word.startsWith(prefix))
                return word.substring(prefix.length());
        }
        return "MISSING";
    }


    private static byte[] jpeg(int index) throws Exception
    {
        var image = new BufferedImage(48, 48, BufferedImage.TYPE_INT_RGB);
        for(int y = 0; y < 48; y++)
        {
            for(int x = 0; x < 48; x++)
            {
                image.setRGB(x, y, (index * 0x331122 + x * 271 + y * 65537) & 0xffffff);
            }
        }
        var bytes = new ByteArrayOutputStream();
        assertTrue(ImageIO.write(image, "JPEG", bytes));
        image.flush();
        return bytes.toByteArray();
    }


    private static final class Node
    {
        private final String id;
        private final Process process;
        private final PrintWriter input;
        private final List<String> lines = new CopyOnWriteArrayList<>();
        private final Thread reader;

        private Node(String id, String role, Path config, Path directory) throws Exception
        {
            this.id = id;
            Path java = Path.of(System.getProperty("java.home"), "bin", "java");
            Path classes = Path.of(OttApplication.class.getProtectionDomain().getCodeSource().getLocation().toURI());
            process = new ProcessBuilder(java.toString(), "-Djava.awt.headless=true", "-Xmx192m",
                    "-cp", classes.toString(), OttApplication.class.getName(), "--role", role,
                    "--config", config.toAbsolutePath().toString()).redirectErrorStream(true).start();
            input = new PrintWriter(new OutputStreamWriter(process.getOutputStream(), StandardCharsets.UTF_8), true);
            reader = new Thread(() ->
            {
                try(var source = new BufferedReader(new InputStreamReader(process.getInputStream(), StandardCharsets.UTF_8));
                        var log = Files.newBufferedWriter(directory.resolve(id + ".log"), StandardCharsets.UTF_8))
                {
                    String line;
                    while((line = source.readLine()) != null)
                    {
                        lines.add(line);
                        log.write(line);
                        log.newLine();
                        log.flush();
                    }
                }
                catch(Exception problem)
                {
                    lines.add("READER_FAILURE " + problem);
                }
            }, "test-process-log-" + id);
            reader.setDaemon(true);
            reader.start();
        }

        void send(String command)
        {
            input.println(command);
            assertFalse(input.checkError(), id + " stdin failed: " + lines);
        }

        String query(String command, Predicate<String> condition, Duration budget) throws Exception
        {
            long began = System.nanoTime();
            int start = lines.size();
            while(System.nanoTime() - began < budget.toNanos())
            {
                send(command);
                Thread.sleep(100);
                for(int i = start; i < lines.size(); i++)
                {
                    String line = lines.get(i);
                    if(condition.test(line))
                        return line;
                }
                assertTrue(process.isAlive(), id + " exited " + lines);
            }
            return fail(id + " timeout " + command + ": " + lines);
        }

        void ready() throws Exception
        {
            long began = System.nanoTime();
            while(lines.stream().noneMatch(line -> line.startsWith("READY node=" + id)))
            {
                assertTrue(process.isAlive(), id + " failed startup: " + lines);
                assertTrue(System.nanoTime() - began < Duration.ofSeconds(20).toNanos(), id + " startup: " + lines);
                Thread.sleep(20);
            }
        }

        void kill() throws Exception
        {
            process.destroyForcibly();
            assertTrue(process.waitFor(4, TimeUnit.SECONDS), id + " JVM did not die");
            reader.join(1000);
            assertFalse(reader.isAlive());
        }

        void finish() throws Exception
        {
            send("quit");
            assertTrue(process.waitFor(8, TimeUnit.SECONDS), id + " failed bounded shutdown: " + lines);
            reader.join(1000);
            assertEquals(0, process.exitValue(), id + " shutdown failed: " + lines);
            assertFalse(reader.isAlive());
        }
    }


    private static final class Bench implements AutoCloseable
    {
        private final Path directory;
        private final Map<String,Node> nodes = new LinkedHashMap<>();
        private final Map<String,Integer> control = new HashMap<>();
        private final Map<String,Integer> data = new HashMap<>();
        private final Map<Integer,String> hashes = new HashMap<>();
        private final Set<Integer> ports = new HashSet<>();
        private final boolean recovery;

        Bench(boolean recovery) throws Exception
        {
            this.recovery = recovery;
            directory = Path.of("..", "experiments", "construction", "028-video", "implement-01",
                    "process-runs", UUID.randomUUID().toString()).toAbsolutePath().normalize();
            Files.createDirectories(directory);
            configure();
        }

        int port(boolean udp) throws Exception
        {
            int value;
            do
            {
                if(udp)
                {
                    try(var socket = new DatagramSocket(0))
                    {
                        value = socket.getLocalPort();
                    }
                }else{
                    try(var socket = new ServerSocket(0))
                    {
                        value = socket.getLocalPort();
                    }
                }
            }
            while(!ports.add(value));
            return value;
        }

        void configure() throws Exception
        {
            List<String> ids = recovery ? List.of("S1", "S2", "R1", "R2", "R3", "R4", "C1", "C2")
                    : List.of("S1", "S2", "R", "C1", "C2", "C3", "C4");
            control.put("B", port(false));
            for(String id : ids)
            {
                control.put(id, port(false));
                data.put(id, port(true));
            }
            var topology = new StringBuilder("node.ids=" + String.join(",", ids) + "\n");
            for(String id : ids)
            {
                String role = id.startsWith("S") ? "SERVER" : id.startsWith("R") ? "RELAY" : "CLIENT";
                String neighbors;
                if(recovery)
                {
                    neighbors = switch(id)
                    {
                        case "S1" -> "S2,R1,R2";
                        case "S2" -> "S1,R3,R4";
                        case "C1" -> "R1,R2";
                        case "C2" -> "R3,R4";
                        case "R1", "R2" -> "S1,C1";
                        case "R3", "R4" -> "S2,C2";
                        default -> throw new IllegalStateException(id);
                    };
                }else{
                    neighbors = id.equals("R") ? "S1,S2,C1,C2,C3,C4" : "R";
                }
                topology.append("node.").append(id).append(".host=127.0.0.1\n")
                        .append("node.").append(id).append(".controlPort=").append(control.get(id)).append('\n')
                        .append("node.").append(id).append(".dataPort=").append(data.get(id)).append('\n')
                        .append("node.").append(id).append(".role=").append(role).append('\n')
                        .append("node.").append(id).append(".neighbors=").append(neighbors).append('\n');
                String profile = "node.id=" + id + "\nnode.role=" + role
                        + "\nbind.host=127.0.0.1\nadvertised.host=127.0.0.1\ncontrol.port=" + control.get(id)
                        + "\ndata.port=" + data.get(id) + "\nbootstrap.host=127.0.0.1\nbootstrap.port=" + control.get("B") + "\n";
                if(role.equals("SERVER"))
                    profile += "streams.file=" + id + "-streams.properties\nmedia.base=" + directory + "\n";
                Files.writeString(directory.resolve(id + ".properties"), profile);
            }
            Files.writeString(directory.resolve("topology.properties"), topology);
            Files.writeString(directory.resolve("B.properties"), "node.id=B\nnode.role=BOOTSTRAP\nbind.host=127.0.0.1\nadvertised.host=127.0.0.1\ncontrol.port="
                    + control.get("B") + "\ntopology.file=topology.properties\n");
            for(int server = 1; server <= 2; server++)
            {
                StringBuilder streams = new StringBuilder("stream.ids=" + uuid(server * 2 - 1) + "," + uuid(server * 2) + "\n");
                for(int index = server * 2 - 1; index <= server * 2; index++)
                {
                    byte[] image = jpeg(index);
                    hashes.put(index, HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(image)));
                    var framed = new ByteArrayOutputStream();
                    framed.write(String.format("%05d", image.length).getBytes(StandardCharsets.US_ASCII));
                    framed.write(image);
                    Files.write(directory.resolve("video" + index + ".Mjpeg"), framed.toByteArray());
                    String key = "stream." + uuid(index);
                    streams.append(key).append(".title=Independent fixture ").append(index).append('\n')
                            .append(key).append(".file=video").append(index).append(".Mjpeg\n")
                            .append(key).append(".fps=10\n").append(key).append(".loop=true\n");
                }
                Files.writeString(directory.resolve("S" + server + "-streams.properties"), streams);
            }
            Files.writeString(directory.resolve("scope.txt"), "Real JVM/TCP/UDP composition; four independent small fixtures, not the four approved media binaries; no G-GUI or human proof.\n" + hashes);
        }

        void start() throws Exception
        {
            List<String> ids = recovery ? List.of("B", "S1", "S2", "R1", "R2", "R3", "R4", "C1", "C2")
                    : List.of("B", "S1", "S2", "R", "C1", "C2", "C3", "C4");
            for(String id : ids)
            {
                String role = id.equals("B") ? "BOOTSTRAP" : id.startsWith("S") ? "SERVER" : id.startsWith("R") ? "RELAY" : "CLIENT";
                var node = new Node(id, role, directory.resolve(id + ".properties"), directory);
                nodes.put(id, node);
                node.ready();
            }
        }

        void play(String client, int index) throws Exception
        {
            nodes.get(client).query("play " + uuid(index), line -> line.equals("PLAY stream=" + uuid(index) + " requested=true"), Duration.ofSeconds(10));
            video(client, index);
        }

        String video(String client, int index) throws Exception
        {
            return nodes.get(client).query("video", line -> line.startsWith("VIDEO phase=PLAYING")
                    && line.contains("selection=" + uuid(index)) && line.contains("lastFrameSha256=" + hashes.get(index)), Duration.ofSeconds(15));
        }

        void stopAll() throws Exception
        {
            List<Node> values = new ArrayList<>(nodes.values());
            java.util.Collections.reverse(values);
            for(Node node : values)
            {
                if(node.process.isAlive())
                    node.finish();
            }
        }

        public void close() throws Exception
        {
            List<Node> values = new ArrayList<>(nodes.values());
            java.util.Collections.reverse(values);
            for(Node node : values)
            {
                if(node.process.isAlive())
                {
                    node.process.destroy();
                    if(!node.process.waitFor(4, TimeUnit.SECONDS))
                    {
                        node.process.destroyForcibly();
                        assertTrue(node.process.waitFor(4, TimeUnit.SECONDS));
                    }
                }
                node.input.close();
                node.reader.join(1000);
                assertFalse(node.reader.isAlive(), node.id + " reader leaked");
            }
        }
    }
}
