import json
import queue
import ssl
import threading

# Protocol: every message, in both directions, is one JSON object followed by "\n".

POLL_SECONDS = 0.05  # max delay before a queued outgoing message is sent


class LineConnection:
    """Newline-delimited JSON messages over a TLS socket.

    All reads and writes happen in a single I/O thread: Python's SSL sockets corrupt the
    stream ("bad record mac") when one thread reads while another writes. Other threads
    only call send(), which queues the message for the I/O thread.
    """

    def __init__(self, sock, on_message, on_close, outbox=None):
        self.sock = sock
        self.on_message = on_message  # called with each received dict, in the I/O thread
        self.on_close = on_close      # called once, in the I/O thread, when the connection ends
        self.outbox = outbox if outbox is not None else queue.Queue()  # JSON strings, no "\n"
        self.buffer = b""
        self.stopping = threading.Event()
        self.thread = None

    def send(self, message):
        self.outbox.put(json.dumps(message))

    def receive_one(self):
        """Blocking read of a single message. Only use before start()."""
        while b"\n" not in self.buffer:
            data = self.sock.recv(65536)
            if not data:
                return None
            self.buffer += data
        line, self.buffer = self.buffer.split(b"\n", 1)
        return json.loads(line)

    def start(self):
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def close(self):
        """Ask the I/O thread to stop; it closes the socket on its way out."""
        self.stopping.set()
        if self.thread is None:
            self.sock.close()

    def _flush_outbox(self):
        self.sock.settimeout(None)  # a send interrupted by a timeout would corrupt the stream
        while True:
            try:
                message = self.outbox.get_nowait()
            except queue.Empty:
                return
            self.sock.sendall((message + "\n").encode("utf-8"))

    def _run(self):
        try:
            while not self.stopping.is_set():
                self._flush_outbox()
                self.sock.settimeout(POLL_SECONDS)
                try:
                    data = self.sock.recv(65536)
                except (TimeoutError, ssl.SSLWantReadError):
                    continue
                if not data:
                    break
                self.buffer += data
                while b"\n" in self.buffer:
                    line, self.buffer = self.buffer.split(b"\n", 1)
                    if line.strip():
                        self.on_message(json.loads(line))
            if self.stopping.is_set():
                self._flush_outbox()  # deliver what was queued before close()
        except (OSError, ValueError) as e:
            print(f"Connection error: {e}")
        finally:
            try:
                self.sock.close()
            except OSError:
                pass
            self.on_close()
