package pt.uminho.esr.ott.client;

import java.awt.BorderLayout;
import java.awt.Dimension;
import java.awt.Graphics;
import java.awt.GraphicsEnvironment;
import java.awt.event.WindowAdapter;
import java.awt.event.WindowEvent;
import java.awt.image.BufferedImage;
import java.time.Duration;
import java.util.Comparator;
import java.util.Map;
import java.util.Objects;
import java.util.UUID;
import javax.swing.DefaultComboBoxModel;
import javax.swing.JButton;
import javax.swing.JComboBox;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JList;
import javax.swing.JPanel;
import javax.swing.ListCellRenderer;
import javax.swing.SwingUtilities;
import pt.uminho.esr.ott.streaming.StreamCatalog;

/** Graphical view only. It does not create an OTT node, transport or assembler. */
public final class VideoPlayer implements AutoCloseable
{
    //* === Atributos e Variáveis === *
    private final JFrame window;
    private final JComboBox<Item> catalog = new JComboBox<>();
    private final JButton play = new JButton("Play");
    private final JButton stop = new JButton("Stop");
    private final JLabel status = new JLabel("IDLE");
    private final Surface surface = new Surface();
    private final StreamingClient client;
    private Map<UUID, StreamCatalog.Entry> lastCatalog = Map.of();



    //* === Construtores === *

    private VideoPlayer(StreamingClient.ControlPort control, Duration shutdownBudget)
    {
        this(control, shutdownBudget, StreamingClient.CatalogPolicy.REQUIRE_CATALOG);
    }


    private VideoPlayer(StreamingClient.ControlPort control, Duration shutdownBudget,
            StreamingClient.CatalogPolicy catalogPolicy)
    {
        window = new JFrame("OTT — catálogo e vídeo");
        window.setDefaultCloseOperation(JFrame.DO_NOTHING_ON_CLOSE);
        catalog.setRenderer(renderer());
        status.putClientProperty("html.disable", Boolean.TRUE);
        JPanel actions = new JPanel();
        actions.add(catalog);
        actions.add(play);
        actions.add(stop);
        window.add(actions, BorderLayout.NORTH);
        window.add(surface, BorderLayout.CENTER);
        window.add(status, BorderLayout.SOUTH);
        window.pack();
        try
        {
            client = new StreamingClient(control, swingUi(), this::render, shutdownBudget, catalogPolicy);
        }
        catch(RuntimeException | Error cause)
        {
            try
            {
                window.dispose();
            }
            catch(RuntimeException | Error secondary)
            {
                if(cause != secondary)
                    cause.addSuppressed(secondary);
            }
            throw cause;
        }
        play.setEnabled(false);
        stop.setEnabled(false);
        catalog.addActionListener(event -> updateButtons(client.snapshot()));
        play.addActionListener(event ->
        {
            Item item = (Item) catalog.getSelectedItem();
            if(item != null)
                client.play(item.id());
        });
        stop.addActionListener(event -> client.stop());
        window.addWindowListener(new WindowAdapter()
        {
            @Override
            public void windowClosing(WindowEvent event)
            {
                client.requestClose();
            }
        });
    }



    //* === Métodos Públicos === *

    public static VideoPlayer openOnEdt(StreamingClient.ControlPort control, Duration shutdownBudget)
    {
        return openOnEdt(control, shutdownBudget, StreamingClient.CatalogPolicy.REQUIRE_CATALOG);
    }


    public static VideoPlayer openOnEdt(StreamingClient.ControlPort control, Duration shutdownBudget,
            StreamingClient.CatalogPolicy catalogPolicy)
    {
        Objects.requireNonNull(catalogPolicy);
        if(GraphicsEnvironment.isHeadless())
            throw new IllegalStateException("GUI_UNAVAILABLE: a real graphical display is required");
        requireEdt();
        Objects.requireNonNull(control);
        Objects.requireNonNull(shutdownBudget);
        if(shutdownBudget.isNegative() || shutdownBudget.isZero())
            throw new IllegalArgumentException("Positive shutdown budget required");
        shutdownBudget.toNanos();
        VideoPlayer player = new VideoPlayer(control, shutdownBudget, catalogPolicy);
        player.window.setVisible(true);
        return player;
    }


    public StreamingClient client()
    {
        return client;
    }


    public boolean awaitTermination(Duration budget) throws InterruptedException
    {
        return client.awaitTermination(budget);
    }


    @Override
    public void close()
    {
        client.requestClose();
    }


    public static StreamingClient.UiPort swingUi()
    {
        return new StreamingClient.UiPort()
        {
            @Override
            public boolean isUiThread()
            {
                return SwingUtilities.isEventDispatchThread();
            }


            @Override
            public boolean execute(Runnable action)
            {
                SwingUtilities.invokeLater(action);
                return true;
            }
        };
    }



    //* === Vista === *

    private void render(StreamingClient.Snapshot snapshot, BufferedImage image)
    {
        requireEdt();
        if(!lastCatalog.equals(snapshot.catalog()))
        {
            Item old = (Item) catalog.getSelectedItem();
            DefaultComboBoxModel<Item> model = new DefaultComboBoxModel<>();
            snapshot.catalog().entrySet().stream().sorted(Comparator.comparing(entry -> entry.getKey().toString()))
                    .forEach(entry -> model.addElement(new Item(entry.getKey(), entry.getValue().info().title(), entry.getValue().metric().isPresent())));
            catalog.setModel(model);
            if(old != null)
            {
                for(int index = 0; index < model.getSize(); index++)
                {
                    if(model.getElementAt(index).id().equals(old.id()))
                        catalog.setSelectedIndex(index);
                }
            }
            lastCatalog = snapshot.catalog();
        }
        String message = switch(snapshot.phase())
        {
            case IDLE -> "Escolhe uma stream";
            case WAITING -> "A aguardar confirmação e imagem";
            case PLAYING -> "A reproduzir";
            case UNAVAILABLE -> snapshot.detail().equals("UNWIRED")
                    ? "Cliente sem ligação à aplicação (UNWIRED)" : "Stream indisponível";
            case STOPPING -> "A parar";
            case CLOSED -> "Fechado";
            case FAILED -> "Falha do cliente";
        };
        status.setText(message);
        surface.image = image;
        surface.repaint();
        updateButtons(snapshot);
        if(snapshot.closeRequested())
        {
            surface.image = null;
            window.dispose();
        }
    }


    private void updateButtons(StreamingClient.Snapshot snapshot)
    {
        Item selected = (Item) catalog.getSelectedItem();
        boolean interactive = !snapshot.closeRequested() && snapshot.phase() != StreamingClient.Phase.FAILED;
        play.setEnabled(interactive && selected != null && selected.available());
        stop.setEnabled(interactive && (snapshot.selection().isPresent() || snapshot.admitted().isPresent()));
    }


    private static ListCellRenderer<Item> renderer()
    {
        return new ListCellRenderer<>()
        {
            private final JLabel label = new JLabel();

            @Override
            public java.awt.Component getListCellRendererComponent(JList<? extends Item> list, Item item,
                    int index, boolean selected, boolean focus)
            {
                label.putClientProperty("html.disable", Boolean.TRUE);
                label.setOpaque(true);
                label.setText(item == null ? "" : item.title() + " [" + item.id() + "]" + (item.available() ? "" : " (indisponível)"));
                label.setBackground(selected ? list.getSelectionBackground() : list.getBackground());
                label.setForeground(selected ? list.getSelectionForeground() : list.getForeground());
                return label;
            }
        };
    }


    private static void requireEdt()
    {
        if(!SwingUtilities.isEventDispatchThread())
            throw new IllegalStateException("Swing requires EDT");
    }


    private record Item(UUID id, String title, boolean available) { }


    private static final class Surface extends JPanel
    {
        //* === Atributos e Variáveis === *
        private BufferedImage image;



        //* === Construtores === *

        Surface()
        {
            setPreferredSize(new Dimension(640, 360));
        }



        //* === Vista === *

        @Override
        protected void paintComponent(Graphics graphics)
        {
            super.paintComponent(graphics);
            if(image != null)
                graphics.drawImage(image, 0, 0, getWidth(), getHeight(), null);
        }
    }
}
