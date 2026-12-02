import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.OptionalLong;
import java.util.UUID;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.function.Consumer;
import javax.swing.SwingUtilities;
import pt.uminho.esr.ott.client.StreamingClient;
import pt.uminho.esr.ott.client.VideoPlayer;
import pt.uminho.esr.ott.routing.RouteMetric;
import pt.uminho.esr.ott.routing.RouteState;
import pt.uminho.esr.ott.streaming.StreamCatalog;
import pt.uminho.esr.ott.streaming.StreamInfo;

public final class ReleaseRegistrationProbe
{
    public static void main(String[] args) throws Exception
    {
        var subscribe = new CountDownLatch(1);
        var releaseEntered = new CountDownLatch(1);
        var permitRegistration = new CountDownLatch(1);
        var releaseRegistered = new CountDownLatch(1);
        List<StreamingClient.Operation> calls = new ArrayList<>();
        List<Consumer<StreamingClient.Reply>> replies = new ArrayList<>();
        StreamingClient.ControlPort port = (operation, callback) ->
        {
            if(operation.action() == StreamingClient.Action.RELEASE)
            {
                releaseEntered.countDown();
                try
                {
                    if(!permitRegistration.await(2, TimeUnit.SECONDS))
                        throw new IllegalStateException("Missing release permission");
                }
                catch(InterruptedException problem)
                {
                    Thread.currentThread().interrupt();
                    throw new IllegalStateException(problem);
                }
            }
            calls.add(operation);
            replies.add(callback);
            if(operation.action() == StreamingClient.Action.RELEASE)
                releaseRegistered.countDown();
            else
                subscribe.countDown();
        };
        var client = new StreamingClient(port, VideoPlayer.swingUi(), (state, image) -> { }, Duration.ofSeconds(2));
        try
        {
            var stream = UUID.randomUUID();
            var info = new StreamInfo(stream, "S", "Diagnostic", 1, 10, UUID.randomUUID());
            client.publishCatalog(0, new StreamCatalog.Snapshot(0, Map.of(stream,
                    new StreamCatalog.Entry(info, RouteState.INACTIVE, Optional.of(new RouteMetric(0, 0)),
                            Optional.empty(), true, OptionalLong.empty()))));
            if(!client.play(stream) || !subscribe.await(2, TimeUnit.SECONDS))
                throw new AssertionError("Subscribe not registered");
            replies.get(0).accept(new StreamingClient.Reply(calls.get(0).operationId(), StreamingClient.ReplyKind.ADMITTED, "ADMITTED"));
            SwingUtilities.invokeLater(client::requestClose);
            if(!releaseEntered.await(2, TimeUnit.SECONDS))
                throw new AssertionError("Release not entered");
            client.close();
            try
            {
                replies.get(1);
                throw new AssertionError("Expected unregistered callback");
            }
            catch(IndexOutOfBoundsException expected)
            {
                System.out.println("U13_WINDOW_CONFIRMED closeReturned=true registeredCallbacks=1 releasePhysicallyRegistered=false");
            }
            permitRegistration.countDown();
            if(!releaseRegistered.await(2, TimeUnit.SECONDS))
                throw new AssertionError("Release not registered after permission");
            replies.get(1).accept(new StreamingClient.Reply(calls.get(1).operationId(), StreamingClient.ReplyKind.RELEASED, "RELEASED"));
            SwingUtilities.invokeAndWait(() -> { });
            if(!client.awaitTermination(Duration.ofSeconds(2)))
                throw new AssertionError("Physical termination missing");
            System.out.println("AFTER_REGISTRATION callbackDelivered=true shutdownComplete=true");
        }
        finally
        {
            permitRegistration.countDown();
            client.requestClose();
        }
    }
}
