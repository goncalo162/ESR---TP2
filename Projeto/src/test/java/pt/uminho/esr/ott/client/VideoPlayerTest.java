package pt.uminho.esr.ott.client;

import static org.junit.jupiter.api.Assertions.*;
import static org.junit.jupiter.api.Assumptions.assumeFalse;
import java.awt.BorderLayout;
import java.awt.Component;
import java.awt.Container;
import java.awt.GraphicsEnvironment;
import java.awt.Window;
import java.awt.event.WindowAdapter;
import java.awt.event.WindowEvent;
import java.awt.image.BufferedImage;
import java.io.IOException;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicLong;
import java.util.concurrent.atomic.AtomicReference;
import java.util.function.Consumer;
import javax.imageio.ImageIO;
import javax.imageio.ImageReadParam;
import javax.imageio.ImageReader;
import javax.imageio.ImageTypeSpecifier;
import javax.imageio.metadata.IIOMetadata;
import javax.imageio.stream.ImageInputStream;
import javax.swing.ComboBoxModel;
import javax.swing.JButton;
import javax.swing.JComboBox;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.SwingUtilities;
import org.junit.jupiter.api.Test;
import pt.uminho.esr.ott.client.StreamingClient.*;
import pt.uminho.esr.ott.routing.RouteMetric;
import pt.uminho.esr.ott.routing.RouteState;
import pt.uminho.esr.ott.streaming.StreamCatalog;
import pt.uminho.esr.ott.streaming.StreamInfo;
import pt.uminho.esr.ott.streaming.StreamPacket;

final class VideoPlayerTest
{
    //* === Atributos e Variáveis === *
    private static final UUID A = new UUID(0, 1);
    private static final UUID B = new UUID(0, 2);
    private static final UUID EPOCH = new UUID(0, 10);
    private static final UUID NEXT_EPOCH = new UUID(0, 11);
    private static final byte[] RGB = Base64.getDecoder().decode("/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAUDBAQEAwUEBAQFBQUGBwwIBwcHBw8LCwkMEQ8SEhEPERETFhwXExQaFRERGCEYGh0dHx8fExciJCIeJBweHx7/2wBDAQUFBQcGBw4ICA4eFBEUHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh7/wAARCAADAAQDASIAAhEBAxEB/8QAHwAAAQUBAQEBAQEAAAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQAAAF9AQIDAAQRBRIhMUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3ODk6Q0RFRkdISUpTVFVWV1hZWmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKTlJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uHi4+Tl5ufo6erx8vP09fb3+Pn6/8QAHwEAAwEBAQEBAQEBAQAAAAAAAAECAwQFBgcICQoL/8QAtREAAgECBAQDBAcFBAQAAQJ3AAECAxEEBSExBhJBUQdhcRMiMoEIFEKRobHBCSMzUvAVYnLRChYkNOEl8RcYGRomJygpKjU2Nzg5OkNERUZHSElKU1RVVldYWVpjZGVmZ2hpanN0dXZ3eHl6goOEhYaHiImKkpOUlZaXmJmaoqOkpaanqKmqsrO0tba3uLm6wsPExcbHyMnK0tPU1dbX2Nna4uPk5ebn6Onq8vP09fb3+Pn6/9oADAMBAAIRAxEAPwCWw0XSNK0jT7ew0y0hia3DlfJVuckZ5z6CiiiuzLoRlhYOSu7H4tmvFGd0MXOnSxlWMVayVSaS0WyTP//Z");
    private static final byte[] GRAY = Base64.getDecoder().decode("/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAUDBAQEAwUEBAQFBQUGBwwIBwcHBw8LCwkMEQ8SEhEPERETFhwXExQaFRERGCEYGh0dHx8fExciJCIeJBweHx7/wAALCAACAAMBAREA/8QAHwAAAQUBAQEBAQEAAAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQAAAF9AQIDAAQRBRIhMUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3ODk6Q0RFRkdISUpTVFVWV1hZWmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKTlJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uHi4+Tl5ufo6erx8vP09fb3+Pn6/9oACAEBAAA/APN/BMEP/CKad+5j/wBSP4R6mv/Z");
    private static final byte[] PROGRESSIVE = Base64.getDecoder().decode("/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAUDBAQEAwUEBAQFBQUGBwwIBwcHBw8LCwkMEQ8SEhEPERETFhwXExQaFRERGCEYGh0dHx8fExciJCIeJBweHx7/2wBDAQUFBQcGBw4ICA4eFBEUHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh7/wgARCAASABQDASIAAhEBAxEB/8QAGAABAQEBAQAAAAAAAAAAAAAAAAQDBQL/xAAZAQACAwEAAAAAAAAAAAAAAAABBAIDBQb/2gAMAwEAAhADEAAAAZ7POAGyIxPuSFS/IGl0v//EABwQAAICAgMAAAAAAAAAAAAAAAIDARMEEgURI//aAAgBAQABBQJYLSS4ZaE9y3YGsrtygmzAWvfmiJIq9Y//xAAmEQABAQQKAwAAAAAAAAAAAAABAAIRITIDBBMxM0FRcXKBobLw/9oACAEDAQE/AZhqHb/QPhW4F9CCeREc4ORnZ79WlUsBlf/EACIRAAECBAcBAAAAAAAAAAAAAAEAAgQRccESITIzNGGC0f/aAAgBAgEBPwHVkRfyLlNwETMRLqTviHKbVyg9hlF//8QAJxAAAgEDAQcFAQAAAAAAAAAAAQIDABESIQQTIiMxM2FBUVJxgaL/2gAIAQEABj8CMSLs/CvojG1/I/KZI1mxyw4YVtT4toGsMtqsaV2MoEhyyeXd9PFKeVnhkXN5Lk+RQESMVCjtxC39UeWvb9vul3RMd+uOnxotLxnI6trX/8QAHhABAAIDAAIDAAAAAAAAAAAAAREhADFBYYGxweH/2gAIAQEAAT8hqoI+h5YfxjVCMIQbQm43u8WQTbgCiTjWskqQAVrRrSZEwbsuiDhwrIhNNL8s88fOGNwsnb0znmBYifOf/9oADAMBAAIAAwAAABAo4D7/xAAeEQEAAgEEAwAAAAAAAAAAAAABESEAEDFBUXGhwf/aAAgBAwEBPxB7lN1VIF3kIomSao4VOVKh7EoueXzoN633P//EABwRAQEAAgIDAAAAAAAAAAAAAAERACFRYYGh8P/aAAgBAgEBPxDYoaBNeFBq1lQYiUEajwQOhI11nx+TPWZ//8QAHBABAQEAAwEBAQAAAAAAAAAAAREhADFhQVGR/9oACAEBAAE/EFd4BfIkwTFIU6VjbELgL2PYPsO+3bIi7G1yFpjeCK56hdKrupG2la2XCY9CRBpV0d481RwhSVCN7e03H4KdVjv6eOKNiRbCVxZX+vPK4zBsGmVWevP/2Q==");



    //* === Lógica === *

    @Test
    void U01_catalogIdentityBoundsAndRevision()
    {
        try(Rig r = new Rig())
        {
            assertEquals(2, r.client.snapshot().catalog().size());
            assertThrows(UnsupportedOperationException.class, () -> r.client.snapshot().catalog().clear());
            assertFalse(r.client.publishCatalog(0, catalog(false)));
            assertFalse(r.client.play(new UUID(9, 9)));
            assertEquals(0, r.control.calls.size());
            assertTrue(r.client.publishCatalog(Long.MAX_VALUE, catalog(false)));
            assertFalse(r.client.publishCatalog(Long.MAX_VALUE, catalog(true)));
            assertFalse(r.client.play(A));
        }
    }


    @Test
    void U02_duplicatePlayKeepsOneTokenAndOneRequest()
    {
        try(Rig r = new Rig())
        {
            assertTrue(r.client.play(A));
            Selection selected = r.client.snapshot().selection().orElseThrow();
            assertTrue(r.client.play(A));
            assertEquals(1, r.control.calls.size());
            assertEquals(selected, r.client.snapshot().selection().orElseThrow());
            r.control.reply(0, ReplyKind.ADMITTED);
            assertTrue(r.client.play(A));
            assertEquals(1, r.control.calls.size());
        }
    }


    @Test
    void U03_admissionAndConfirmationAreNotVideo()
    {
        try(Rig r = new Rig())
        {
            r.client.play(A);
            Selection selected = r.client.snapshot().selection().orElseThrow();
            assertTrue(r.client.confirm(selected, 0, EPOCH).isEmpty());
            r.control.reply(0, ReplyKind.ADMITTED);
            assertEquals(Phase.WAITING, r.client.snapshot().phase());
            Context context = r.client.confirm(selected, 0, EPOCH).orElseThrow();
            assertEquals(Phase.WAITING, r.client.snapshot().phase());
            assertTrue(r.client.offer(context, frame(A, EPOCH, 0, GRAY)));
            r.client.decodeOne();
            assertEquals(Phase.WAITING, r.client.snapshot().phase());
            r.ui.drain();
            assertEquals(Phase.PLAYING, r.client.snapshot().phase());
            assertEquals(0, r.client.snapshot().lastPresented());
            assertEquals(1, r.client.snapshot().presented());
        }
    }


    @Test
    void U04_switchWaitsForActualReleaseAndIgnoresDuplicateOldCallbacks()
    {
        try(Rig r = new Rig())
        {
            r.activate(A);
            r.client.play(B);
            assertEquals(Action.RELEASE, r.control.calls.get(1).action());
            assertEquals(2, r.control.calls.size());
            assertEquals(A, r.client.snapshot().admitted().orElseThrow().streamId());
            assertEquals(Phase.STOPPING, r.client.snapshot().phase());
            r.control.reply(0, ReplyKind.ADMITTED);
            assertEquals(2, r.control.calls.size());
            r.control.reply(1, ReplyKind.RELEASED);
            assertEquals(Action.SUBSCRIBE, r.control.calls.get(2).action());
            assertEquals(B, r.control.calls.get(2).selection().streamId());
            r.control.reply(2, ReplyKind.ADMITTED);
            assertEquals(B, r.client.snapshot().admitted().orElseThrow().streamId());
        }
    }


    @Test
    void U05_stopBeforeAckStillReleasesLaterAdmission()
    {
        try(Rig r = new Rig())
        {
            r.client.play(A);
            r.client.stop();
            assertTrue(r.client.snapshot().controlPending());
            r.control.reply(0, ReplyKind.ADMITTED);
            assertEquals(2, r.control.calls.size());
            assertEquals(Action.RELEASE, r.control.calls.get(1).action());
            assertTrue(r.client.snapshot().selection().isEmpty());
            r.control.reply(1, ReplyKind.RELEASED);
            r.ui.drain();
            assertEquals(Phase.IDLE, r.client.snapshot().phase());
            assertTrue(r.client.snapshot().admitted().isEmpty());
        }
    }


    @Test
    void U06_closeIsNonblockingIdempotentAndWaitsForReleaseAndUi()
    {
        try(Rig r = new Rig())
        {
            r.activate(A);
            r.client.close();
            r.client.close();
            assertEquals(2, r.control.calls.size());
            assertFalse(r.client.snapshot().shutdownComplete());
            r.control.reply(1, ReplyKind.RELEASED);
            assertFalse(r.client.snapshot().shutdownComplete());
            r.ui.drain();
            assertTrue(r.client.snapshot().shutdownComplete());
            assertEquals(Phase.CLOSED, r.client.snapshot().phase());
            assertFalse(r.client.play(A));
        }
    }


    @Test
    void U07_contextRevisionEpochAndWatermarkRemainCorrelated()
    {
        try(Rig r = new Rig())
        {
            Context old = r.activate(A);
            r.client.offer(old, frame(A, EPOCH, 5, GRAY));
            r.client.decodeOne();
            r.ui.drain();
            Selection selected = r.client.snapshot().selection().orElseThrow();
            assertTrue(r.client.confirm(selected, 0, EPOCH).isEmpty());
            Context rebound = r.client.confirm(selected, 1, EPOCH).orElseThrow();
            assertFalse(r.client.offer(old, frame(A, EPOCH, 6, GRAY)));
            assertFalse(r.client.offer(rebound, frame(A, EPOCH, 5, GRAY)));
            assertTrue(r.client.offer(rebound, frame(A, EPOCH, 6, GRAY)));
            Context next = r.client.confirm(selected, Long.MAX_VALUE, NEXT_EPOCH).orElseThrow();
            assertTrue(r.client.offer(next, frame(A, NEXT_EPOCH, 0, GRAY)));
            assertTrue(r.client.confirm(selected, Long.MAX_VALUE, EPOCH).isEmpty());
            assertFalse(r.client.offer(next, frame(B, NEXT_EPOCH, 1, GRAY)));
            assertFalse(r.client.offer(next, frame(A, EPOCH, 1, GRAY)));
        }
    }


    @Test
    void U08_catalogLossAndTrustedRecoveryPreserveAdmittedIntention()
    {
        try(Rig r = new Rig())
        {
            Context first = r.activate(A);
            r.client.offer(first, frame(A, EPOCH, 0, GRAY));
            r.client.decodeOne();
            r.ui.drain();
            r.client.publishCatalog(1, catalog(false));
            r.ui.drain();
            assertNull(r.image);
            assertEquals(Phase.UNAVAILABLE, r.client.snapshot().phase());
            assertFalse(r.client.offer(first, frame(A, EPOCH, 1, GRAY)));
            r.client.publishCatalog(2, catalog(true));
            Selection selected = r.client.snapshot().selection().orElseThrow();
            Context recovered = r.client.confirm(selected, 1, EPOCH).orElseThrow();
            assertTrue(r.client.offer(recovered, frame(A, EPOCH, 1, GRAY)));
            assertEquals(1, r.control.calls.size());
        }
    }


    @Test
    void U08_trustedContextSurvivesCatalogLossButNotExplicitRevocation()
    {
        try(Rig r = new Rig(VideoPlayerTest::reader, CatalogPolicy.TRUST_CONFIRMED_CONTEXT))
        {
            Context first = r.activate(A);
            r.client.offer(first, frame(A, EPOCH, 0, GRAY));
            r.client.decodeOne();
            r.ui.drain();
            var image = r.image;
            r.client.publishCatalog(1, catalog(false));
            r.ui.drain();
            assertSame(image, r.image);
            assertEquals(Phase.PLAYING, r.client.snapshot().phase());
            assertFalse(r.client.play(B), "Catalog still gates new selection");
            assertTrue(r.client.offer(first, frame(A, EPOCH, 1, GRAY)));
            r.client.decodeOne();
            r.ui.drain();
            assertEquals(1, r.client.snapshot().lastPresented());
            assertTrue(r.client.revoke(first));
            r.ui.drain();
            assertEquals(Phase.UNAVAILABLE, r.client.snapshot().phase());
            assertFalse(r.client.offer(first, frame(A, EPOCH, 2, GRAY)));
            Context replacement = r.client.confirm(r.client.snapshot().selection().orElseThrow(), 1, EPOCH).orElseThrow();
            assertFalse(r.client.offer(first, frame(A, EPOCH, 3, GRAY)));
            assertFalse(r.client.offer(replacement, frame(A, EPOCH, 1, GRAY)));
            assertEquals(1, r.control.calls.size());
        }
    }


    @Test
    void U09_headlessCannotClaimGuiAndOpeningOffEdtCannotCreateWindow()
    {
        IllegalStateException failure = assertThrows(IllegalStateException.class,
                () -> VideoPlayer.openOnEdt(StreamingClient.unwired(), Duration.ofSeconds(1)));
        assertTrue(failure.getMessage().contains(GraphicsEnvironment.isHeadless() ? "GUI_UNAVAILABLE" : "EDT"));
    }


    @Test
    void catalogRefreshKeepsSelectionAndControlsDuringPlayback() throws Exception
    {
        assumeFalse(GraphicsEnvironment.isHeadless(), "Swing window requires a graphical display");
        var playerRef = new AtomicReference<VideoPlayer>();
        var control = new Control();
        var focused = new CountDownLatch(1);
        var playback = new AtomicReference<Context>();
        var windowRef = new AtomicReference<JFrame>();
        var stopPosition = new AtomicReference<java.awt.Point>();
        var model = new AtomicReference<ComboBoxModel<?>>();
        var selected = new AtomicReference<Object>();
        SwingUtilities.invokeAndWait(() ->
        {
            var existing = Set.of(Window.getWindows());
            var player = VideoPlayer.openOnEdt(control, Duration.ofSeconds(2), CatalogPolicy.TRUST_CONFIRMED_CONTEXT);
            playerRef.set(player);
            var window = Arrays.stream(Window.getWindows())
                    .filter(candidate -> candidate instanceof JFrame && candidate.isShowing() && !existing.contains(candidate))
                    .map(JFrame.class::cast).findFirst().orElseThrow();
            windowRef.set(window);
            window.addWindowFocusListener(new WindowAdapter()
            {
                @Override
                public void windowGainedFocus(WindowEvent event)
                {
                    focused.countDown();
                }
            });
            if(window.isFocused())
                focused.countDown();
            player.client().publishCatalog(0, catalog(true));
        });
        var player = playerRef.get();
        var window = windowRef.get();
        try
        {
            await(focused);
            SwingUtilities.invokeAndWait(() ->
            {
                var combo = component(window, JComboBox.class, null).orElseThrow();
                var play = component(window, JButton.class, "Play").orElseThrow();
                var stop = component(window, JButton.class, "Stop").orElseThrow();
                stopPosition.set(SwingUtilities.convertPoint(stop, 0, 0, window));
                combo.setSelectedIndex(1);
                selected.set(combo.getSelectedItem());
                model.set(combo.getModel());
                play.doClick(0);
                assertEquals(B, control.calls.getFirst().selection().streamId());
                control.reply(0, ReplyKind.ADMITTED);
                playback.set(player.client().confirm(player.client().snapshot().admitted().orElseThrow(), 0, EPOCH)
                        .orElseThrow());
                var entries = new LinkedHashMap<>(catalog(true).entries());
                var row = entries.get(B);
                entries.put(B, new StreamCatalog.Entry(row.info(), row.state(), Optional.of(new RouteMetric(450, 1)),
                        Optional.empty(), true, OptionalLong.empty()));
                player.client().publishCatalog(1, new StreamCatalog.Snapshot(0, entries));
            });
            assertTrue(player.client().offer(playback.get(), frame(B, EPOCH, 0, RGB)));
            awaitPresented(player.client(), 1);
            SwingUtilities.invokeAndWait(() ->
            {
                var combo = component(window, JComboBox.class, null).orElseThrow();
                assertSame(model.get(), combo.getModel(), "RTT alone must not replace the combo box model");
                assertSame(selected.get(), combo.getSelectedItem());
                player.client().publishCatalog(2, new StreamCatalog.Snapshot(0, Map.of()));
            });
            SwingUtilities.invokeAndWait(() ->
            {
                var combo = component(window, JComboBox.class, null).orElseThrow();
                var play = component(window, JButton.class, "Play").orElseThrow();
                var stop = component(window, JButton.class, "Stop").orElseThrow();
                assertNotNull(combo.getSelectedItem(), "A withdrawn row must keep its identity in the chooser");
                assertFalse(play.isEnabled());
                assertTrue(stop.isEnabled());
                assertEquals(stopPosition.get(), SwingUtilities.convertPoint(stop, 0, 0, window));
                assertEquals(B, player.client().snapshot().admitted().orElseThrow().streamId());
                assertEquals(Phase.PLAYING, player.client().snapshot().phase());
            });
            assertTrue(player.client().offer(playback.get(), frame(B, EPOCH, 1, GRAY)));
            awaitPresented(player.client(), 2);
            player.client().publishCatalog(3, catalog(true));
            SwingUtilities.invokeAndWait(() ->
            {
                var combo = component(window, JComboBox.class, null).orElseThrow();
                var play = component(window, JButton.class, "Play").orElseThrow();
                var stop = component(window, JButton.class, "Stop").orElseThrow();
                assertEquals(selected.get(), combo.getSelectedItem());
                assertFalse(play.isEnabled(), "Play for the active selection remains disabled");
                assertTrue(stop.isEnabled());
                assertEquals(stopPosition.get(), SwingUtilities.convertPoint(stop, 0, 0, window));
                assertTrue(stop.getWidth() > 0 && stopPosition.get().x + stop.getWidth() <= window.getWidth());
                assertEquals(1, control.calls.size());
                combo.setSelectedIndex(0);
                assertTrue(play.isEnabled(), "A different available stream can still be selected");
                model.set(combo.getModel());
                combo.setPopupVisible(true);
                assertTrue(combo.isPopupVisible());
            });

            var onlyCurrent = new StreamCatalog.Snapshot(0, Map.of(B, catalog(true).entries().get(B)));
            for(long revision = 4; revision <= 8; revision++)
            {
                player.client().publishCatalog(revision, revision % 2 == 0 ? onlyCurrent : catalog(true));
                SwingUtilities.invokeAndWait(() ->
                {
                    var combo = component(window, JComboBox.class, null).orElseThrow();
                    var play = component(window, JButton.class, "Play").orElseThrow();
                    var stop = component(window, JButton.class, "Stop").orElseThrow();
                    assertSame(model.get(), combo.getModel(), "A catalog withdrawal must not replace an open menu");
                    assertTrue(combo.isPopupVisible());
                    assertTrue(play.isEnabled(), "The button must stay available for the user's selected option");
                    assertTrue(stop.isEnabled());
                    assertEquals(stopPosition.get(), SwingUtilities.convertPoint(stop, 0, 0, window));
                });
            }
            SwingUtilities.invokeAndWait(() ->
                    component(window, JComboBox.class, null).orElseThrow().setPopupVisible(false));
            SwingUtilities.invokeAndWait(() ->
            {
                var play = component(window, JButton.class, "Play").orElseThrow();
                play.doClick(0);
                assertEquals(1, control.calls.size(), "A withdrawn option cannot release the current stream");
                assertEquals(Phase.PLAYING, player.client().snapshot().phase());
                assertEquals(B, player.client().snapshot().admitted().orElseThrow().streamId());
                var layout = (BorderLayout) window.getContentPane().getLayout();
                var status = (JLabel) layout.getLayoutComponent(BorderLayout.SOUTH);
                assertTrue(status.getText().contains("A stream escolhida está indisponível"));
            });
            player.client().publishCatalog(9, catalog(true));
            SwingUtilities.invokeAndWait(() ->
            {
                var play = component(window, JButton.class, "Play").orElseThrow();
                assertEquals(1, control.calls.size(), "A new catalog must not replay the click");
                play.doClick(0);
                assertEquals(2, control.calls.size());
                assertEquals(StreamingClient.Action.RELEASE, control.calls.getLast().action());
                control.reply(1, ReplyKind.RELEASED);
                assertEquals(3, control.calls.size());
                assertEquals(A, control.calls.getLast().selection().streamId());
            });
        }
        finally
        {
            SwingUtilities.invokeAndWait(() ->
            {
                player.close();
                for(int index = 0; index < control.calls.size(); index++)
                {
                    var action = control.calls.get(index).action();
                    control.reply(index, action == StreamingClient.Action.RELEASE ? ReplyKind.RELEASED : ReplyKind.REFUSED);
                }
                player.client().controlStopped();
            });
            assertTrue(player.awaitTermination(Duration.ofSeconds(2)));
        }
    }


    private static void awaitPresented(StreamingClient client, long count) throws InterruptedException
    {
        long start = System.nanoTime();
        while(client.snapshot().presented() < count && System.nanoTime() - start < TimeUnit.SECONDS.toNanos(2))
            Thread.sleep(10);
        assertEquals(count, client.snapshot().presented());
    }


    private static <T extends Component> Optional<T> component(Container parent, Class<T> type, String button)
    {
        for(var child : parent.getComponents())
        {
            if(type.isInstance(child) && (button == null || child instanceof JButton item && item.getText().equals(button)))
                return Optional.of(type.cast(child));
            if(child instanceof Container nested)
            {
                var found = component(nested, type, button);
                if(found.isPresent())
                    return found;
            }
        }
        return Optional.empty();
    }


    @Test
    void U10_independentJpegTypesDecodeBoundedPixels() throws Exception
    {
        for(byte[] jpeg : List.of(GRAY, RGB, PROGRESSIVE))
        {
            BufferedImage image = StreamingClient.decodeJpeg(jpeg, VideoPlayerTest::reader);
            assertTrue(image.getWidth() > 0);
            assertTrue(image.getHeight() > 0);
            assertTrue((long) image.getWidth() * image.getHeight() <= StreamingClient.MAX_PIXELS);
            image.flush();
        }
        BufferedImage gray = StreamingClient.decodeJpeg(GRAY, VideoPlayerTest::reader);
        assertEquals(3, gray.getWidth());
        assertEquals(2, gray.getHeight());
        assertEquals(0, gray.getRaster().getSample(0, 0, 0));
        gray.flush();
    }


    @Test
    void U11_invalidJpegIsRejectedBeforeReaderOrDestination() throws Exception
    {
        List<byte[]> invalid = new ArrayList<>();
        invalid.add(new byte[]{1, 2, 3, 4});
        invalid.add(Arrays.copyOf(GRAY, GRAY.length - 1));
        invalid.add(Arrays.copyOf(GRAY, GRAY.length + 1));
        invalid.add(new byte[StreamPacket.MAX_FRAME_BYTES + 1]);
        byte[] dimensions = GRAY.clone();
        int sof = findSof(dimensions);
        dimensions[sof + 7] = 0x10;
        dimensions[sof + 8] = 0x01;
        invalid.add(dimensions);
        byte[] pixels = GRAY.clone();
        pixels[sof + 5] = 0x10;
        pixels[sof + 6] = 0x00;
        pixels[sof + 7] = 0x10;
        pixels[sof + 8] = 0x00;
        invalid.add(pixels);
        for(byte[] jpeg : invalid)
        {
            assertThrows(StreamingClient.DecodeException.class,
                    () -> StreamingClient.decodeJpeg(jpeg, input -> { fail("reader reached"); return null; }));
        }
    }


    @Test
    void U11_badFrameDoesNotPoisonNextValidFrame()
    {
        try(Rig r = new Rig())
        {
            Context context = r.activate(A);
            r.client.offer(context, frame(A, EPOCH, 0, new byte[]{1, 2, 3, 4}));
            r.client.decodeOne();
            assertEquals(1, r.client.snapshot().invalid());
            assertTrue(r.client.failure().isEmpty());
            r.client.offer(context, frame(A, EPOCH, 1, GRAY));
            r.client.decodeOne();
            r.ui.drain();
            assertEquals(Phase.PLAYING, r.client.snapshot().phase());
        }
    }


    @Test
    void U12_nullAndDistinctReaderResultsCleanResources() throws Exception
    {
        for(boolean distinct : List.of(false, true))
        {
            StubReader stub = new StubReader();
            stub.distinct = distinct;
            stub.nullResult = !distinct;
            AtomicReference<ImageInputStream> input = new AtomicReference<>();
            assertThrows(IllegalStateException.class, () -> StreamingClient.decodeJpeg(GRAY, stream ->
            {
                input.set(stream);
                return stub;
            }));
            assertEquals(1, stub.disposals);
            assertThrows(IOException.class, () -> input.get().read());
            if(distinct)
                assertEquals(1, stub.other.flushes);
        }
        assertThrows(IllegalStateException.class, () -> StreamingClient.decodeJpeg(GRAY, input -> null));
    }


    @Test
    void U12_checkedUncheckedAndSecondaryKeepPrimaryWithoutSelfSuppression()
    {
        StubReader checked = new StubReader();
        IOException io = new IOException("READ_PRIMARY");
        checked.io = io;
        IOException failure = assertThrows(IOException.class,
                () -> StreamingClient.decodeJpeg(GRAY, input -> checked));
        assertSame(io, failure.getCause());
        assertEquals(1, checked.disposals);
        RuntimeException primary = new IllegalStateException("PRIMARY");
        for(RuntimeException secondary : List.of(primary, new IllegalArgumentException("SECONDARY")))
        {
            StubReader stub = new StubReader();
            stub.unchecked = primary;
            stub.cleanup = secondary;
            assertSame(primary, assertThrows(RuntimeException.class,
                    () -> StreamingClient.decodeJpeg(GRAY, input -> stub)));
            assertEquals(1, stub.disposals);
        }
        assertEquals(1, primary.getSuppressed().length);
        assertNotSame(primary, primary.getSuppressed()[0]);
    }


    @Test
    void U13_realSwingDispatchAndDecodeUseDifferentThreads() throws Exception
    {
        Control control = new Control();
        CountDownLatch releaseRegistered = new CountDownLatch(1);
        ControlPort observedControl = (operation, callback) ->
        {
            control.request(operation, callback);
            if(operation.action() == Action.RELEASE)
                releaseRegistered.countDown();
        };
        CountDownLatch displayed = new CountDownLatch(1);
        StubReader stub = new StubReader();
        stub.onRead = () -> assertFalse(SwingUtilities.isEventDispatchThread());
        StreamingClient client = new StreamingClient(observedControl, VideoPlayer.swingUi(), (snapshot, image) ->
        {
            assertTrue(SwingUtilities.isEventDispatchThread());
            if(image != null)
                displayed.countDown();
        }, Duration.ofSeconds(2), System::nanoTime, input -> stub, true);
        try
        {
            client.publishCatalog(0, catalog(true));
            client.play(A);
            control.reply(0, ReplyKind.ADMITTED);
            Context context = client.confirm(client.snapshot().selection().orElseThrow(), 0, EPOCH).orElseThrow();
            client.offer(context, frame(A, EPOCH, 0, GRAY));
            assertTrue(displayed.await(2, TimeUnit.SECONDS));
        }
        finally
        {
            long began = System.nanoTime();
            long budget = Duration.ofSeconds(2).toNanos();
            client.close();
            assertTrue(releaseRegistered.await(Math.max(0, budget - (System.nanoTime() - began)), TimeUnit.NANOSECONDS));
            control.reply(1, ReplyKind.RELEASED);
            SwingUtilities.invokeAndWait(() -> { });
            long remaining = budget - (System.nanoTime() - began);
            assertTrue(remaining > 0);
            assertTrue(client.awaitTermination(Duration.ofNanos(remaining)));
        }
    }


    @Test
    void U14_pendingAndReadySlotsCoalesceUnderSlowUi()
    {
        try(Rig r = new Rig())
        {
            Context context = r.activate(A);
            for(int sequence = 0; sequence < 100; sequence++)
            {
                assertTrue(r.client.offer(context, frame(A, EPOCH, sequence, GRAY)));
                assertEquals(1, r.client.snapshot().pendingFrames());
            }
            assertEquals(99, r.client.snapshot().replaced());
            r.client.decodeOne();
            assertEquals(1, r.client.snapshot().readyImages());
            r.client.offer(context, frame(A, EPOCH, 100, GRAY));
            r.client.decodeOne();
            assertEquals(1, r.client.snapshot().readyImages());
            r.ui.drain();
            assertEquals(100, r.client.snapshot().lastPresented());
            assertEquals(1, r.client.snapshot().presented());
        }
    }


    @Test
    void U15_oneUiRunnableAndNoLostWakeup()
    {
        try(Rig r = new Rig())
        {
            r.activate(A);
            for(int i = 1; i < 50; i++)
            {
                r.client.publishCatalog(i, catalog(true));
            }
            assertEquals(1, r.ui.queue.size());
            r.ui.drain();
            assertEquals(1, r.ui.maximum);
            r.client.stop();
            assertEquals(1, r.ui.queue.size());
            r.control.reply(1, ReplyKind.RELEASED);
            r.ui.drain();
            assertEquals(Phase.IDLE, r.client.snapshot().phase());
        }
    }


    @Test
    void U16_staleDecodeAfterStopNeverReachesView() throws Exception
    {
        StubReader stub = new StubReader();
        CountDownLatch entered = new CountDownLatch(1);
        CountDownLatch finish = new CountDownLatch(1);
        stub.onRead = () ->
        {
            entered.countDown();
            await(finish);
        };
        try(Rig r = new Rig(input -> stub))
        {
            Context context = r.activate(A);
            r.client.offer(context, frame(A, EPOCH, 0, GRAY));
            Thread decode = new Thread(r.client::decodeOne);
            decode.start();
            try
            {
                assertTrue(entered.await(2, TimeUnit.SECONDS));
                r.client.stop();
                assertTrue(r.client.snapshot().decoding());
                assertFalse(r.client.decodeOne());
                r.ui.drain();
                assertNull(r.image);
            }
            finally
            {
                finish.countDown();
                decode.join(2000);
            }
            assertFalse(decode.isAlive());
            r.ui.drain();
            assertNull(r.image);
            assertEquals(0, r.client.snapshot().presented());
        }
    }


    @Test
    void U16_reentrantViewMutationCannotBeSwallowedIntoSuccess()
    {
        Ui ui = new Ui();
        Control control = new Control();
        AtomicReference<StreamingClient> ref = new AtomicReference<>();
        StreamingClient client = new StreamingClient(control, ui, (snapshot, image) ->
        {
            if(image != null)
            {
                try
                {
                    ref.get().stop();
                }
                catch(IllegalStateException expected)
                {
                    assertSame(expected, ref.get().failure().orElseThrow());
                }
            }
        }, Duration.ofSeconds(1), () -> 0, VideoPlayerTest::reader, false);
        ref.set(client);
        client.publishCatalog(0, catalog(true));
        client.play(A);
        control.reply(0, ReplyKind.ADMITTED);
        Context context = client.confirm(client.snapshot().selection().orElseThrow(), 0, EPOCH).orElseThrow();
        client.offer(context, frame(A, EPOCH, 0, GRAY));
        client.decodeOne();
        ui.drain();
        assertEquals(Phase.FAILED, client.snapshot().phase());
        assertEquals(0, client.snapshot().presented());
        client.close();
        client.controlStopped();
        ui.drain();
    }


    @Test
    void U17_unwiredAndUiRejectionNeverBecomeAdmission()
    {
        Ui ui = new Ui();
        StreamingClient unwired = new StreamingClient(StreamingClient.unwired(), ui, (s, i) -> { },
                Duration.ofSeconds(1), () -> 0, VideoPlayerTest::reader, false);
        unwired.publishCatalog(0, catalog(true));
        unwired.play(A);
        ui.drain();
        assertEquals(Phase.UNAVAILABLE, unwired.snapshot().phase());
        assertEquals("UNWIRED", unwired.snapshot().detail());
        assertTrue(unwired.snapshot().admitted().isEmpty());
        unwired.close();
        ui.drain();
        try(Rig r = new Rig())
        {
            r.ui.drain();
            r.ui.reject = true;
            r.client.play(A);
            assertEquals(Phase.FAILED, r.client.snapshot().phase());
            assertEquals(0, r.control.calls.size());
        }
    }


    @Test
    void U17_unexpectedDecoderErrorIsFatalAndStable()
    {
        StubReader stub = new StubReader();
        AssertionError primary = new AssertionError("DECODER_FATAL");
        stub.fatal = primary;
        try(Rig r = new Rig(input -> stub))
        {
            Context context = r.activate(A);
            r.client.offer(context, frame(A, EPOCH, 0, GRAY));
            r.client.decodeOne();
            assertSame(primary, r.client.failure().orElseThrow());
            assertEquals(Phase.FAILED, r.client.snapshot().phase());
            assertEquals(1, stub.disposals);
            assertFalse(r.client.offer(context, frame(A, EPOCH, 1, GRAY)));
        }
    }


    @Test
    void U18_globalDeadlineCannotFreeStalledDecode() throws Exception
    {
        StubReader stub = new StubReader();
        CountDownLatch entered = new CountDownLatch(1);
        CountDownLatch finish = new CountDownLatch(1);
        stub.onRead = () -> { entered.countDown(); await(finish); };
        try(Rig r = new Rig(input -> stub))
        {
            Context context = r.activate(A);
            r.client.offer(context, frame(A, EPOCH, 0, GRAY));
            Thread decode = new Thread(r.client::decodeOne);
            decode.start();
            try
            {
                assertTrue(entered.await(2, TimeUnit.SECONDS));
                r.client.close();
                r.control.reply(1, ReplyKind.RELEASED);
                r.ui.drain();
                r.time.set(1_000_000_000L);
                assertFalse(r.client.awaitTermination(Duration.ofSeconds(1)));
                assertTrue(r.client.snapshot().decoding());
                assertFalse(r.client.snapshot().workerTerminated());
                assertFalse(r.client.decodeOne());
                Throwable primary = r.client.failure().orElseThrow();
                assertFalse(r.client.awaitTermination(Duration.ofSeconds(1)));
                assertSame(primary, r.client.failure().orElseThrow());
            }
            finally
            {
                finish.countDown();
                decode.join(2000);
            }
            r.ui.drain();
            assertFalse(decode.isAlive());
            assertTrue(r.client.awaitTermination(Duration.ofSeconds(1)));
        }
    }


    @Test
    void U19_refusedReleaseAndBadCorrelationRetainPhysicalCredit()
    {
        try(Rig r = new Rig())
        {
            r.activate(A);
            r.client.play(B);
            r.control.reply(1, ReplyKind.REFUSED);
            assertEquals(2, r.control.calls.size());
            assertTrue(r.client.snapshot().admitted().isPresent());
            assertEquals(Phase.FAILED, r.client.snapshot().phase());
            r.client.close();
            assertFalse(r.client.snapshot().shutdownComplete());
            r.client.controlStopped();
            r.ui.drain();
            assertTrue(r.client.snapshot().shutdownComplete());
        }
        try(Rig r = new Rig())
        {
            r.client.play(A);
            r.control.replies.getFirst().accept(new Reply(UUID.randomUUID(), ReplyKind.ADMITTED, "WRONG"));
            assertTrue(r.client.snapshot().controlPending());
            assertTrue(r.client.snapshot().admitted().isEmpty());
            assertEquals(Phase.FAILED, r.client.snapshot().phase());
            r.control.reply(0, ReplyKind.ADMITTED);
            assertEquals(Action.RELEASE, r.control.calls.get(1).action());
        }
    }



    //* === Auxiliar === *

    @Test
    void U12_U17_presenterReadIOExceptionAndRuntimeCleanupMustFail()
    {
        presenterCleanupFailure(new IllegalStateException("DISPOSE_RUNTIME"));
    }


    @Test
    void U12_U17_presenterReadIOExceptionAndErrorCleanupMustFail()
    {
        presenterCleanupFailure(new AssertionError("DISPOSE_ERROR"));
    }


    @Test
    void U12_presenterReadIOExceptionWithSuccessfulCleanupRemainsRecoverable()
    {
        StubReader stub = new StubReader();
        stub.io = new IOException("READ_PRIMARY");
        try(Rig r = new Rig(input -> stub))
        {
            Context context = r.activate(A);
            assertTrue(r.client.offer(context, frame(A, EPOCH, 0, GRAY)));
            assertTrue(r.client.decodeOne());
            assertEquals(1, stub.disposals);
            assertEquals(1, r.client.snapshot().invalid());
            assertEquals("INVALID_JPEG", r.client.snapshot().detail());
            assertEquals(Phase.WAITING, r.client.snapshot().phase());
            assertTrue(r.client.failure().isEmpty());
            assertTrue(r.client.secondaryFailure().isEmpty());
            stub.io = null;
            assertTrue(r.client.offer(context, frame(A, EPOCH, 1, GRAY)));
            assertTrue(r.client.decodeOne());
            r.ui.drain();
            assertEquals(Phase.PLAYING, r.client.snapshot().phase());
            assertEquals(1, r.client.snapshot().presented());
            assertEquals(2, stub.disposals);
        }
    }


    private static void presenterCleanupFailure(Throwable cleanup)
    {
        StubReader stub = new StubReader();
        IOException read = new IOException("READ_PRIMARY");
        stub.io = read;
        if(cleanup instanceof RuntimeException runtime)
            stub.cleanup = runtime;
        else
            stub.cleanupError = (Error) cleanup;
        try(Rig r = new Rig(input -> stub))
        {
            Context context = r.activate(A);
            assertTrue(r.client.offer(context, frame(A, EPOCH, 0, GRAY)));
            assertTrue(r.client.decodeOne());
            Snapshot afterFirst = r.client.snapshot();
            Optional<Throwable> primary = r.client.failure();
            Optional<Throwable> secondary = r.client.secondaryFailure();
            int disposedAfterFirst = stub.disposals;
            boolean nextOffered = r.client.offer(context, frame(A, EPOCH, 1, GRAY));
            boolean nextDecode = r.client.decodeOne();
            System.out.println("CLEANUP_ORACLE type=" + cleanup.getClass().getSimpleName()
                    + " phase=" + afterFirst.phase() + " primary=" + primary.isPresent()
                    + " secondary=" + secondary.isPresent() + " nextOffered=" + nextOffered
                    + " nextDecode=" + nextDecode + " disposals=" + stub.disposals);
            assertAll(
                    () -> assertEquals(Phase.FAILED, afterFirst.phase()),
                    () -> assertInstanceOf(StreamingClient.DecodeException.class, primary.orElseThrow()),
                    () -> assertSame(read, primary.orElseThrow().getCause()),
                    () -> assertSame(cleanup, secondary.orElseThrow()),
                    () -> assertArrayEquals(new Throwable[]{cleanup}, primary.orElseThrow().getSuppressed()),
                    () -> assertEquals(0, afterFirst.invalid()),
                    () -> assertFalse(nextOffered),
                    () -> assertFalse(nextDecode),
                    () -> assertEquals(1, disposedAfterFirst),
                    () -> assertEquals(1, stub.disposals),
                    () -> assertEquals(0, r.client.snapshot().pendingFrames()),
                    () -> assertEquals(0, r.client.snapshot().readyImages()),
                    () -> assertFalse(r.client.snapshot().decoding()));
            r.client.stop();
            r.ui.drain();
            assertSame(primary.orElseThrow(), r.client.failure().orElseThrow());
            assertSame(cleanup, r.client.secondaryFailure().orElseThrow());
        }
    }

    @Test
    void U18_viewCloseFailureCannotClaimPhysicalCleanup()
    {
        Ui ui = new Ui();
        AtomicLong time = new AtomicLong();
        RuntimeException primary = new IllegalStateException("VIEW_CLOSE");
        StreamingClient client = new StreamingClient(StreamingClient.unwired(), ui, (snapshot, image) ->
        {
            if(snapshot.closeRequested())
                throw primary;
        }, Duration.ofSeconds(1), time::get, VideoPlayerTest::reader, false);
        client.close();
        ui.drain();
        assertSame(primary, client.failure().orElseThrow());
        assertFalse(client.snapshot().shutdownComplete(), "View did not confirm disposal");
        time.set(1_000_000_000L);
        assertFalse(assertDoesNotThrow(() -> client.awaitTermination(Duration.ofSeconds(1))));
        assertSame(primary, client.failure().orElseThrow());
    }

    @Test
    void U04_rapidSelectionsCoalesceWithoutParallelControlOperations()
    {
        try(Rig r = new Rig())
        {
            r.client.play(A);
            r.client.play(B);
            r.client.play(A);
            assertEquals(1, r.control.calls.size());
            Selection newest = r.client.snapshot().selection().orElseThrow();
            assertNotEquals(newest, r.control.calls.getFirst().selection());
            r.control.reply(0, ReplyKind.ADMITTED);
            assertEquals(2, r.control.calls.size());
            r.control.reply(1, ReplyKind.RELEASED);
            assertEquals(3, r.control.calls.size());
            assertEquals(newest, r.control.calls.get(2).selection());
        }
    }


    @Test
    void U07_maxSequenceAndSameEpochRebindDoNotWrapOrReplay()
    {
        try(Rig r = new Rig())
        {
            Context first = r.activate(A);
            r.client.offer(first, frame(A, EPOCH, Long.MAX_VALUE, GRAY));
            r.client.decodeOne();
            r.ui.drain();
            assertTrue(r.client.revoke(first));
            assertFalse(r.client.revoke(first));
            Context next = r.client.confirm(r.client.snapshot().selection().orElseThrow(), 1, EPOCH).orElseThrow();
            assertFalse(r.client.offer(next, frame(A, EPOCH, 0, GRAY)));
            assertEquals(Long.MAX_VALUE, r.client.snapshot().lastPresented());
        }
    }


    @Test
    void U16_readyImageIsDiscardedWhenStopPrecedesUiDispatch()
    {
        try(Rig r = new Rig())
        {
            Context first = r.activate(A);
            r.client.offer(first, frame(A, EPOCH, 0, GRAY));
            r.client.decodeOne();
            assertEquals(1, r.client.snapshot().readyImages());
            r.client.stop();
            r.ui.drain();
            assertNull(r.image);
            assertEquals(0, r.client.snapshot().presented());
            assertEquals(0, r.client.snapshot().readyImages());
        }
    }


    @Test
    void U17_inlineUiAdapterIsRejectedWithoutRendering()
    {
        UiPort inline = new UiPort()
        {
            public boolean isUiThread() { return true; }
            public boolean execute(Runnable runnable) { runnable.run(); return true; }
        };
        StreamingClient client = new StreamingClient(StreamingClient.unwired(), inline,
                (s, i) -> fail("inline view must not run"), Duration.ofSeconds(1), () -> 0,
                VideoPlayerTest::reader, false);
        client.publishCatalog(0, catalog(true));
        assertEquals(Phase.FAILED, client.snapshot().phase());
        assertFalse(client.play(A));
        client.close();
    }


    @Test
    void U17_throwingControlAdapterCannotReleaseItsPhysicalReservation()
    {
        Ui ui = new Ui();
        RuntimeException expected = new IllegalStateException("ADAPTER");
        StreamingClient client = new StreamingClient((op, result) -> { throw expected; }, ui,
                (s, i) -> { }, Duration.ofSeconds(1), () -> 0, VideoPlayerTest::reader, false);
        client.publishCatalog(0, catalog(true));
        client.play(A);
        assertSame(expected, client.failure().orElseThrow());
        assertTrue(client.snapshot().controlPending());
        client.close();
        ui.drain();
        assertFalse(client.snapshot().shutdownComplete());
        client.controlStopped();
        ui.drain();
        assertTrue(client.snapshot().shutdownComplete());
    }


    @Test
    void U18_uiMustNotWaitForCleanup()
    {
        try(Rig r = new Rig())
        {
            r.client.close();
            r.ui.onUi = true;
            assertThrows(IllegalStateException.class, () -> r.client.awaitTermination(Duration.ofSeconds(1)));
            r.ui.onUi = false;
            r.ui.drain();
            assertTrue(r.client.snapshot().shutdownComplete());
        }
    }


    @Test
    void U19_refusedAdmissionAndOldCallbackDoNotRestartSelection()
    {
        try(Rig r = new Rig())
        {
            r.client.play(A);
            r.control.reply(0, ReplyKind.REFUSED);
            assertEquals(1, r.control.calls.size());
            assertTrue(r.client.snapshot().admitted().isEmpty());
            r.control.reply(0, ReplyKind.ADMITTED);
            assertTrue(r.client.snapshot().admitted().isEmpty());
            r.client.play(B);
            assertEquals(2, r.control.calls.size());
            r.control.reply(0, ReplyKind.ADMITTED);
            assertTrue(r.client.snapshot().admitted().isEmpty());
            r.control.reply(1, ReplyKind.ADMITTED);
            assertEquals(B, r.client.snapshot().admitted().orElseThrow().streamId());
        }
    }

    private static ImageReader reader(ImageInputStream input)
    {
        return ImageIO.getImageReadersByFormatName("JPEG").next();
    }


    private static StreamCatalog.Snapshot catalog(boolean available)
    {
        Map<UUID, StreamCatalog.Entry> entries = new LinkedHashMap<>();
        for(UUID id : List.of(A, B))
        {
            var info = new StreamInfo(id, "S", "<html>literal " + id, 1, 25, EPOCH);
            entries.put(id, new StreamCatalog.Entry(info, available ? RouteState.INACTIVE : RouteState.UNAVAILABLE,
                    available ? Optional.of(new RouteMetric(0, 0)) : Optional.empty(),
                    Optional.empty(), true, OptionalLong.empty()));
        }
        return new StreamCatalog.Snapshot(0, entries);
    }


    private static FrameAssembler.Frame frame(UUID stream, UUID epoch, long sequence, byte[] bytes)
    {
        List<FrameAssembler.Frame> output = new ArrayList<>();
        try(FrameAssembler assembler = new FrameAssembler(stream, FrameAssembler.Limits.defaults(), () -> 0,
                value -> { output.add(value); return FrameAssembler.OfferResult.ADMITTED; }))
        {
            var context = assembler.installContext(0, epoch).handle().orElseThrow();
            int count = 1 + (bytes.length - 1) / 1136;
            for(int index = 0; index < count; index++)
            {
                byte[] payload = Arrays.copyOfRange(bytes, index * 1136, Math.min(bytes.length, (index + 1) * 1136));
                assembler.accept(context, new StreamPacket(stream, epoch, sequence, 0, bytes.length, index, count, payload));
            }
        }
        return output.getFirst();
    }


    private static int findSof(byte[] bytes)
    {
        for(int i = 0; i + 1 < bytes.length; i++)
        {
            if((bytes[i] & 255) == 255 && (bytes[i + 1] & 255) == 192)
                return i;
        }
        throw new AssertionError("Fixture SOF absent");
    }


    private static void await(CountDownLatch latch)
    {
        try
        {
            assertTrue(latch.await(2, TimeUnit.SECONDS));
        }
        catch(InterruptedException cause)
        {
            Thread.currentThread().interrupt();
            throw new AssertionError(cause);
        }
    }


    private static final class Ui implements UiPort
    {
        final ArrayDeque<Runnable> queue = new ArrayDeque<>();
        boolean onUi;
        boolean reject;
        int maximum;

        public boolean isUiThread() { return onUi; }

        public boolean execute(Runnable action)
        {
            if(reject)
                return false;
            queue.add(action);
            maximum = Math.max(maximum, queue.size());
            return true;
        }

        void drain()
        {
            onUi = true;
            try
            {
                int count = 0;
                while(!queue.isEmpty())
                {
                    assertTrue(++count < 100, "UI dispatch did not converge");
                    queue.remove().run();
                }
            }
            finally
            {
                onUi = false;
            }
        }
    }


    private static final class Control implements ControlPort
    {
        final List<Operation> calls = new ArrayList<>();
        final List<Consumer<Reply>> replies = new ArrayList<>();

        public void request(Operation operation, Consumer<Reply> completion)
        {
            calls.add(operation);
            replies.add(completion);
        }

        void reply(int index, ReplyKind kind)
        {
            replies.get(index).accept(new Reply(calls.get(index).operationId(), kind, kind.name()));
        }
    }


    private static final class Rig implements AutoCloseable
    {
        final Ui ui = new Ui();
        final Control control = new Control();
        final AtomicLong time = new AtomicLong();
        final StreamingClient client;
        BufferedImage image;

        Rig() { this(VideoPlayerTest::reader); }

        Rig(ReaderFactory factory)
        {
            this(factory, CatalogPolicy.REQUIRE_CATALOG);
        }

        Rig(ReaderFactory factory, CatalogPolicy policy)
        {
            client = new StreamingClient(control, ui, (snapshot, value) -> image = value,
                    Duration.ofSeconds(1), time::get, factory, false, policy);
            client.publishCatalog(0, catalog(true));
        }

        Context activate(UUID stream)
        {
            client.play(stream);
            control.reply(control.calls.size() - 1, ReplyKind.ADMITTED);
            return client.confirm(client.snapshot().selection().orElseThrow(), 0, EPOCH).orElseThrow();
        }

        public void close()
        {
            ui.reject = false;
            client.close();
            client.controlStopped();
            ui.drain();
            assertFalse(client.snapshot().decoding());
        }
    }


    private static final class CountingImage extends BufferedImage
    {
        int flushes;

        CountingImage() { super(3, 2, BufferedImage.TYPE_BYTE_GRAY); }

        public void flush()
        {
            flushes++;
            super.flush();
        }
    }


    private static final class StubReader extends ImageReader
    {
        boolean nullResult;
        boolean distinct;
        IOException io;
        RuntimeException unchecked;
        RuntimeException cleanup;
        Error cleanupError;
        Error fatal;
        Runnable onRead = () -> { };
        CountingImage other;
        int disposals;

        StubReader() { super(null); }

        public String getFormatName() { return "JPEG"; }
        public int getNumImages(boolean search) { return 1; }
        public int getWidth(int index) { return 3; }
        public int getHeight(int index) { return 2; }
        public Iterator<ImageTypeSpecifier> getImageTypes(int index)
        {
            return List.of(ImageTypeSpecifier.createFromBufferedImageType(BufferedImage.TYPE_BYTE_GRAY)).iterator();
        }
        public IIOMetadata getStreamMetadata() { return null; }
        public IIOMetadata getImageMetadata(int index) { return null; }

        public BufferedImage read(int index, ImageReadParam param) throws IOException
        {
            onRead.run();
            if(io != null)
                throw io;
            if(unchecked != null)
                throw unchecked;
            if(fatal != null)
                throw fatal;
            if(nullResult)
                return null;
            if(distinct)
            {
                other = new CountingImage();
                return other;
            }
            return param.getDestination();
        }

        public void dispose()
        {
            disposals++;
            if(cleanup != null)
                throw cleanup;
            if(cleanupError != null)
                throw cleanupError;
        }
    }
}
