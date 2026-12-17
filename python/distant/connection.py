import json
import queue
import select
import socket
import ssl
import threading

# Protocol: every message, in both directions, is one JSON object followed by "\n".


class Outbox(queue.Queue):
    """Outgoing messages (JSON strings, no "\n"). Filling it wakes the I/O thread up, so
    messages leave at once instead of when that thread next looks."""

    def __init__(self):
        super().__init__()
        self.wake_receiver, self.wake_sender = socket.socketpair()
        self.wake_receiver.setblocking(False)
        self.wake_sender.setblocking(False)

    def put(self, item, block=True, timeout=None):
        super().put(item, block, timeout)
        self.wake()

    def wake(self):
        try:
            self.wake_sender.send(b"x")
        except OSError:
            pass  # already full of wake-ups (or closed): nothing to add

    def clear_wake(self):
        """Call before emptying the queue, so that a later put() is never missed."""
        try:
            while self.wake_receiver.recv(4096):
                pass
        except BlockingIOError:
            pass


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
        self.outbox = outbox if outbox is not None else Outbox()
        # Send small messages right away instead of waiting to group them
        sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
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
        self.outbox.wake()
        if self.thread is None:
            self.sock.close()

    def _flush_outbox(self):
        self.outbox.clear_wake()
        messages = []
        while True:
            try:
                messages.append(self.outbox.get_nowait() + "\n")
            except queue.Empty:
                break
        if messages:
            self.sock.settimeout(None)  # a send interrupted by a timeout would corrupt the stream
            self.sock.sendall("".join(messages).encode("utf-8"))

    def _read_available(self):
        """Handle everything already received, without waiting. False once the other side has closed."""
        self.sock.settimeout(0)
        while True:
            try:
                data = self.sock.recv(65536)
            except (BlockingIOError, ssl.SSLWantReadError):
                return True
            if not data:
                return False
            self.buffer += data
            while b"\n" in self.buffer:
                line, self.buffer = self.buffer.split(b"\n", 1)
                if line.strip():
                    self.on_message(json.loads(line))

    def _run(self):
        try:
            while not self.stopping.is_set():
                self._flush_outbox()
                # Read before waiting: TLS may hold data that select() can't see
                if not self._read_available():
                    break
                select.select([self.sock, self.outbox.wake_receiver], [], [])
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
