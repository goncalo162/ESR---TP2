# A01–A06 — Excertos reais e numerados

Inspeção estática; não são resultados de F01–F20/V-022.

## A01: Projeto/src/main/java/pt/uminho/esr/ott/streaming/StreamPacket.java

```text
13: public record StreamPacket(UUID streamId, UUID sessionId, long frameSeq,
14:         long mediaTimeUs, long frameLength, int fragmentIndex,
15:         int fragmentCount, byte[] payload) {
16: 
17:     public static final int MAGIC = 0x4f545431;
18:     public static final int VERSION = 1;
19:     public static final int HEADER_BYTES = 64;
20:     public static final int MAX_DATAGRAM_BYTES = 1200;
21:     public static final int MAX_PAYLOAD_BYTES = 1136;
22:     public static final int MAX_FRAME_BYTES = 2_097_152;
23:     public static final int MAX_FRAGMENTS = 1847;
24: 
25:     public StreamPacket {
26:         validateIdentity(streamId, sessionId, frameSeq, mediaTimeUs);
27:         if (payload == null) throw new IllegalArgumentException("Missing payload");
28:         validateFragment(frameLength, fragmentIndex, fragmentCount, payload.length);
29:         payload = payload.clone();
30:     }
31: 
32:     @Override
33:     public byte[] payload() {
34:         return payload.clone();
35:     }
36: 
37:     private static void validateIdentity(UUID streamId, UUID sessionId, long seq, long time) {
38:         if (streamId == null || sessionId == null || seq < 0 || time < 0)
39:             throw new IllegalArgumentException("Invalid identity or counter");
40:     }
41: 
42:     private static void validateFragment(long length, int index, int count, int payloadSize) {
43:         // Validate bounds before arithmetic, narrowing or any payload-sized allocation.
44:         if (length < 1 || length > MAX_FRAME_BYTES)
45:             throw new IllegalArgumentException("Frame length outside UDP cap");
46:         int expectedCount = 1 + (int) ((length - 1) / MAX_PAYLOAD_BYTES);
47:         if (count < 1 || count > MAX_FRAGMENTS || count != expectedCount || index < 0 || index >= count)
48:             throw new IllegalArgumentException("Invalid fragment index/count");
49:         long offset = (long) index * MAX_PAYLOAD_BYTES;
50:         int expectedPayload = (int) Math.min(MAX_PAYLOAD_BYTES, length - offset);
51:         if (payloadSize != expectedPayload)
52:             throw new IllegalArgumentException("Payload length does not match fragment");
```

```text
70:         return decode(datagram, 0, datagram.length);
71:     }
72: 
73:     /** Parses only the declared region; surrounding receive-buffer bytes are ignored. */
74:     public static StreamPacket decode(byte[] buffer, int offset, int length) throws ProtocolException {
75:         if (buffer == null || offset < 0 || length < HEADER_BYTES + 1 || length > MAX_DATAGRAM_BYTES
76:                 || offset > buffer.length || length > buffer.length - offset)
77:             throw invalid("Invalid datagram region/length");
78:         ByteBuffer input = ByteBuffer.wrap(buffer, offset, length).slice().order(ByteOrder.BIG_ENDIAN);
79:         if (input.getInt() != MAGIC) throw invalid("Invalid OTT1 magic");
80:         if (Byte.toUnsignedInt(input.get()) != VERSION)
81:             throw new ProtocolException(ErrorCode.UNSUPPORTED_VERSION, "Unsupported UDP version");
82:         if (input.get() != 0 || Short.toUnsignedInt(input.getShort()) != HEADER_BYTES)
83:             throw invalid("Invalid flags/header length");
84:         UUID stream = new UUID(input.getLong(), input.getLong());
85:         UUID session = new UUID(input.getLong(), input.getLong());
86:         long seq = input.getLong();
87:         long time = input.getLong();
88:         long frameLength = Integer.toUnsignedLong(input.getInt());
89:         int index = Short.toUnsignedInt(input.getShort());
90:         int count = Short.toUnsignedInt(input.getShort());
91:         try {
92:             validateIdentity(stream, session, seq, time);
93:             validateFragment(frameLength, index, count, length - HEADER_BYTES);
94:         } catch (IllegalArgumentException ex) {
95:             throw new ProtocolException(ErrorCode.INVALID_MESSAGE, ex.getMessage(), ex);
96:         }
97:         // No untrusted frame-sized allocation: only the fully validated fragment is copied.
98:         byte[] payload = new byte[length - HEADER_BYTES];
99:         input.get(payload);
100:         return new StreamPacket(stream, session, seq, time, frameLength, index, count, payload);
101:     }
102: 
103:     /** Splits a bounded frame without retaining its mutable input array. */
104:     public static List<StreamPacket> fragment(UUID streamId, UUID sessionId,
```

## A02: Projeto/src/main/java/pt/uminho/esr/ott/config/RuntimeConfiguration.java

```text
14:     private static final Duration MIN_DURATION = Duration.ofMillis(1);
15:     private static final Duration MAX_DURATION = Duration.ofMillis(Integer.MAX_VALUE);
16:     private static final RuntimeConfiguration DEFAULTS = new RuntimeConfiguration(
17:                 new Control(Duration.ofMillis(2000), Duration.ofMillis(3000), 64, 256, Duration.ofMillis(3000)),
18:                 new Overlay(Duration.ofMillis(3000), Duration.ofMillis(500), Duration.ofMillis(5000), 10, 4096),
19:                 new Monitoring(Duration.ofMillis(1000), Duration.ofMillis(1000), 3, .2),
20:                 new Routing(Duration.ofMillis(2000), Duration.ofMillis(8000), 4096, Duration.ofMillis(16000), 10,
21:                         Duration.ofMillis(3000), 3, 20, 3, Duration.ofMillis(5000)),
22:                 new Subscription(Duration.ofMillis(6000), Duration.ofMillis(2000)),
23:                 new Video(256, 8, Duration.ofMillis(250)), new Source(99999));
```

```text
169:     public record Video(int egressCapacity, int reassemblyMaxFrames, Duration reassemblyDeadline)
170:     {
171: 
172:         //* === Construtor === *
173: 
174:         public Video
175:         {
176:             range(egressCapacity, 1, 256, "egressCapacity");
177:             range(reassemblyMaxFrames, 1, 8, "reassemblyMaxFrames");
178:             duration(reassemblyDeadline, "reassemblyDeadline");
179:         }
180:     }
```

```text
207:     private static void duration(Duration value, String name)
208:     {
209:         Objects.requireNonNull(value, name);
210:         // Compare before converting: an arbitrary Duration can overflow toMillis/toNanos.
211:         if(value.compareTo(MIN_DURATION) < 0 || value.compareTo(MAX_DURATION) > 0
212:                 || value.getNano() % 1_000_000 != 0)
213:             throw new IllegalArgumentException(name + " must fit positive integer milliseconds");
214:     }
215: }
```

## A02: Projeto/src/main/java/pt/uminho/esr/ott/config/ConfigurationLoader.java

```text
274:                     ? new RuntimeConfiguration.Subscription(lease, renew)
275:                     : null;
276: 
277:             Integer egress = optionalInteger(p, file, "video.egress.capacity", video.egressCapacity(), 1, 256, errors);
278:             Integer frames = optionalInteger(p, file, "video.reassembly.max.frames", video.reassemblyMaxFrames(), 1, 8, errors);
279:             Duration deadline = optionalDuration(p, file, "video.reassembly.deadline.ms", video.reassemblyDeadline(), errors);
280: 
281:             video = allPresent(egress, frames, deadline)
282:                     ? new RuntimeConfiguration.Video(egress, frames, deadline)
283:                     : null;
284:         }
```

```text
329:     private static Duration optionalDuration(Properties p, Path file, String key,
330:                                               Duration defaultValue, List<ConfigurationProblem> errors)
331:     {
332:         Integer millis = optionalInteger(p, file, key, Math.toIntExact(defaultValue.toMillis()),
333:                 1, Integer.MAX_VALUE, errors);
334:         return millis == null ? null : Duration.ofMillis(millis.longValue());
335:     }
```

## A03/A04: Projeto/src/main/java/pt/uminho/esr/ott/streaming/StreamForwarder.java

```text
51:     public interface DatagramSender {
52:         boolean send(Neighbor.Session session, byte[] datagram);
53:     }
54: 
55:     @FunctionalInterface
56:     public interface LocalDeliveryPort {
57:         boolean deliver(UUID streamId, byte[] datagram);
58:     }
59: 
```

```text
125:     public StreamForwarder(Supplier<RoutingService.Snapshot> snapshots,
126:             DatagramSender sender, LocalDeliveryPort localDelivery, int egressCapacity) {
127:         this(snapshots, sender, localDelivery, egressCapacity, System::nanoTime, host -> Optional.empty());
128:     }
129: 
130:     public StreamForwarder(Supplier<RoutingService.Snapshot> snapshots,
131:             DatagramSender sender, LocalDeliveryPort localDelivery, int egressCapacity,
132:             LongSupplier clock) {
133:         this(snapshots, sender, localDelivery, egressCapacity, clock, host -> Optional.empty());
134:     }
135: 
136:     public StreamForwarder(Supplier<RoutingService.Snapshot> snapshots,
137:             DatagramSender sender, LocalDeliveryPort localDelivery, int egressCapacity,
138:             LongSupplier clock, CachedAddressLookup addressLookup) {
139:         this.snapshots = Objects.requireNonNull(snapshots, "snapshots");
140:         this.sender = Objects.requireNonNull(sender, "sender");
141:         this.localDelivery = Objects.requireNonNull(localDelivery, "localDelivery");
142:         this.clock = Objects.requireNonNull(clock, "clock");
143:         this.addressLookup = Objects.requireNonNull(addressLookup, "addressLookup");
144:         if (egressCapacity < 1 || egressCapacity > 256)
145:             throw new IllegalArgumentException("egressCapacity must be in 1..256");
146:         this.egressCapacity = egressCapacity;
147:         localWorker = new Thread(this::localFrameLoop, "ott-video-local-source");
148:         localWorker.setDaemon(true);
149:         localWorker.start();
150:     }
```

```text
176:             throw unexpected;
177:         }
178: 
179:         try {
180:             RoutingService.Snapshot snapshot = currentSnapshot();
181:             Route.Confirmation confirmation = snapshot.forwarding().get(packet.streamId());
182:             if (confirmation == null) {
183:                 discard(packet.streamId(), DiscardReason.NO_ROUTE);
184:                 pruneEgress(snapshot);
185:                 return false;
186:             }
187:             if (!confirmation.serverEpoch().equals(packet.sessionId())) {
188:                 discard(packet.streamId(), DiscardReason.STALE_EPOCH);
189:                 pruneEgress(snapshot);
190:                 return false;
191:             }
192:             Optional<Route.Confirmation> visible = visible(confirmation);
193:             if (visible.isEmpty()) {
194:                 discard(packet.streamId(), DiscardReason.NO_ROUTE);
195:                 pruneEgress(snapshot);
196:                 return false;
197:             }
198:             confirmation = visible.orElseThrow();
199:             if (confirmation.localSource() || confirmation.upstream().isEmpty()
200:                     || !matches(confirmation.upstream().orElseThrow(), remote)) {
201:                 discard(packet.streamId(), DiscardReason.UNAUTHORIZED_UPSTREAM);
202:                 pruneEgress(snapshot);
203:                 return false;
204:             }
205:             return forwardValidated(packet, datagram.clone(), confirmation, snapshot);
206:         } catch (RuntimeException unexpected) {
207:             recordFailure(unexpected);
208:             discard(packet.streamId(), DiscardReason.INTERNAL_FAILURE);
209:             throw unexpected;
```

```text
352:         if (closed) {
353:             discard(packet.streamId(), DiscardReason.CLOSED);
354:             return false;
355:         }
356:         if (failure.get() != null) {
357:             discard(packet.streamId(), DiscardReason.INTERNAL_FAILURE);
358:             return false;
359:         }
360:         if (!confirmation.streamId().equals(packet.streamId())
361:                 || !confirmation.serverEpoch().equals(packet.sessionId())) {
362:             discard(packet.streamId(), DiscardReason.STALE_EPOCH);
363:             return false;
364:         }
365:         if (!markUnique(packet)) return false;
366: 
367:         MutableMetrics counts = metrics.computeIfAbsent(packet.streamId(), ignored -> new MutableMetrics());
368:         counts.accepted.incrementAndGet();
369:         boolean accepted = false;
370:         if (!confirmation.localConsumers().isEmpty()) {
371:             try {
372:                 if (localDelivery.deliver(packet.streamId(), datagram.clone())) {
373:                     counts.localDelivered.incrementAndGet();
374:                     accepted = true;
375:                 } else {
376:                     counts.discard(DiscardReason.LOCAL_DELIVERY_FAILED);
377:                 }
378:             } catch (RuntimeException failure) {
379:                 counts.discard(DiscardReason.LOCAL_DELIVERY_FAILED);
380:                 recordFailure(failure);
381:             }
```

## A03/A04: Projeto/src/main/java/pt/uminho/esr/ott/app/OttApplication.java

```text
774:                 LongSupplier clock) throws IOException
775:         {
776:             shutdownTimeout = config.runtime().control().shutdownTimeout();
777:             var transportRef = new AtomicReference<UdpTransport>();
778:             forwarder = new StreamForwarder(snapshots,
779:                     (session, datagram) ->
780:                     {
781:                         UdpTransport current = transportRef.get();
782:                         return current != null && current.send(session, datagram);
783:                     },
784:                     (streamId, datagram) -> false,
785:                     config.runtime().video().egressCapacity(), clock,
786:                     host ->
787:                     {
788:                         UdpTransport current = transportRef.get();
789:                         return current == null ? Optional.empty() : current.cachedAddresses(host);
790:                     });
791:             try
792:             {
```

## A01: Projeto/src/test/java/pt/uminho/esr/ott/streaming/StreamPacketTest.java

```text
312:     @Test void U08_valueDoesNotExposeMutablePayload() {
313:         StreamPacket value = packet(0, 0, 1, 0, 1, new byte[]{(byte) 0xaa});
314:         value.payload()[0] = 0;
315:         assertArrayEquals(new byte[]{(byte) 0xaa}, value.payload());
316:     }
317: 
318:     @Test void U08_decoderOwnsPayloadAfterReceiveBufferReuse() throws Exception {
319:         byte[] input = fixture("small");
320:         StreamPacket packet = assertDoesNotThrow(() -> StreamPacket.decode(input));
321:         assertNotNull(packet, "decode behavior is required before ownership can be verified");
322:         input[64] = 0;
323:         assertArrayEquals(new byte[]{0x41, 0x42, 0x43}, packet.payload());
324:     }
325: 
326:     @Test void U08_fragmentationOwnsPayloadAndReturnsImmutableList() {
327:         byte[] original = {(byte) 0xaa};
328:         List<StreamPacket> packets = StreamPacket.fragment(STREAM, SESSION, 0, 0, original);
329:         assertEquals(1, packets.size());
330:         original[0] = 0;
331:         assertArrayEquals(new byte[]{(byte) 0xaa}, packets.getFirst().payload());
332:         assertThrows(UnsupportedOperationException.class, () -> packets.add(packets.getFirst()));
333:     }
334: 
335:     @Test void U06_absentIdsAndPayloadAreRejectedExplicitly() {
336:         assertThrows(IllegalArgumentException.class,
337:                 () -> new StreamPacket(null, SESSION, 0, 0, 1, 0, 1, new byte[1]));
338:         assertThrows(IllegalArgumentException.class,
339:                 () -> new StreamPacket(STREAM, null, 0, 0, 1, 0, 1, new byte[1]));
340:         assertThrows(IllegalArgumentException.class, () -> packet(0, 0, 1, 0, 1, null));
341:         assertThrows(IllegalArgumentException.class,
```

## A06: Projeto/pom.xml

```text
12:     <name>ESR - Serviço OTT de Streaming</name>
13:     <description>Entrega de multimédia através de uma rede overlay aplicacional.</description>
14: 
15:     <properties>
16:         <maven.compiler.release>21</maven.compiler.release>
17:         <junit.jupiter.version>5.13.4</junit.jupiter.version>
18:         <maven.surefire.version>3.5.4</maven.surefire.version>
19:         <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
20:         <project.reporting.outputEncoding>UTF-8</project.reporting.outputEncoding>
21:     </properties>
22: 
23:     <dependencies>
24:         <dependency>
25:             <groupId>org.junit.jupiter</groupId>
26:             <artifactId>junit-jupiter</artifactId>
27:             <version>${junit.jupiter.version}</version>
28:             <scope>test</scope>
29:         </dependency>
```

```text
46:                 <artifactId>maven-compiler-plugin</artifactId>
47:                 <version>3.13.0</version>
48:             </plugin>
49:             <plugin>
50:                 <groupId>org.apache.maven.plugins</groupId>
51:                 <artifactId>maven-surefire-plugin</artifactId>
52:                 <version>${maven.surefire.version}</version>
53:                 <configuration>
54:                     <!-- A partir da TASK-003, um build sem testes é uma falha. -->
55:                     <failIfNoTests>true</failIfNoTests>
```

