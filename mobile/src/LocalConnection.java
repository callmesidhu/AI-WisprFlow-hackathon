package org.ashasathi.mobile;

import java.io.*;
import java.net.*;
import java.util.Set;
import java.util.concurrent.*;

/** Loopback keeps the browser's microphone origin trustworthy. The LAN hop is HTTP. */
final class LocalConnection implements Closeable {
    final ServerSocket server;
    private final InetAddress target;
    private final ExecutorService pool = Executors.newCachedThreadPool();
    private final Semaphore capacity = new Semaphore(24);
    private final Set<Socket> sockets = ConcurrentHashMap.newKeySet();

    LocalConnection(InetAddress target, int preferredPort) throws IOException {
        this.target = target;
        InetAddress loopback = InetAddress.getByName("127.0.0.1");
        ServerSocket listener;
        try { listener = new ServerSocket(preferredPort, 16, loopback); }
        catch (BindException unavailable) { listener = new ServerSocket(0, 16, loopback); }
        server = listener;
        pool.execute(this::accept);
    }
    private void accept() {
        while (!server.isClosed()) {
            try {
                Socket client = server.accept();
                if (!capacity.tryAcquire()) { client.close(); continue; }
                sockets.add(client);
                pool.execute(() -> connect(client));
            } catch (IOException | RejectedExecutionException stopped) { return; }
        }
    }
    private void connect(Socket client) {
        try (Socket local = client; Socket remote = new Socket()) {
            sockets.add(remote);
            try {
                remote.connect(new InetSocketAddress(target, 3000), 5000);
                remote.setSoTimeout(100000);
                local.setSoTimeout(100000);
                pool.execute(() -> copy(local,remote));
                copy(remote,local);
            } finally { sockets.remove(remote); }
        } catch (IOException | RejectedExecutionException ignored) {
            // WebView reports navigation and request failures.
        } finally { sockets.remove(client); capacity.release(); }
    }
    private static void copy(Socket from, Socket to) {
        try {
            InputStream in = from.getInputStream();
            OutputStream out = to.getOutputStream();
            byte[] buffer = new byte[16384];
            int n;
            while ((n=in.read(buffer))!=-1) out.write(buffer,0,n);
            to.shutdownOutput();
        } catch (IOException ignored) { }
    }
    public void close() {
        try { server.close(); } catch (IOException ignored) { }
        for (Socket socket : sockets) try { socket.close(); } catch (IOException ignored) { }
        pool.shutdownNow();
    }
}
