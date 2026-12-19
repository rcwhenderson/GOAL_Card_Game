import argparse
import os
import select
import socket
import threading
import traceback
from connection import LineConnection
from decks import deck_problem
from game import GOALGame
from tailscale import TailscaleError, own_address
from version import VERSION

LOCAL_ADDRESS = '127.0.0.1'
PORT = 12345
PLAYERS = ("Player 1", "Player 2")

# Actions that must not wait for the game's lock. "target" answers an ask_for_target, and the
# thread asking holds the lock while it waits, so taking the lock here would deadlock.
# "chose_card_to_play" is the same for cards that make you pick from a list (Lord Demonos...).
# The other two only read state.
LOCK_FREE_ACTIONS = {"target", "chose_card_to_play", "show_button", "get_deck_size"}


class Table:
    """One game and its two players. Its fields are protected by Server.lock, except the game
    itself, which has its own lock because a game action can wait a long time for a player."""

    def __init__(self):
        self.connections = {}  # player -> LineConnection
        self.decks = {}        # player -> (name, cards)
        self.started = False
        self.game = None
        self.game_lock = threading.RLock()

    def is_over(self):
        return self.game is not None and self.game.game_over


class Server:
    """Accepts players and runs their games, one after the other, until stop().

    The connections are not encrypted: the server must only listen on this computer's own address
    and on its Tailscale address (Tailscale encrypts everything), never on every interface.
    """

    def __init__(self, addresses, port=PORT):
        self.addresses = addresses
        self.port = port
        self.lock = threading.Lock()  # never held while waiting for a game or a player
        self.table = None             # the one new players join
        self.open_connections = set()  # includes the players still looking at the end of an older game
        self.stopping = threading.Event()
        self.listeners = []
        self.thread = None

    def start(self):
        """Start listening. Raises OSError if an address can't be used (a server already runs...)."""
        try:
            for address in self.addresses:
                listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self.listeners.append(listener)
                if os.name == "nt":
                    # There, SO_REUSEADDR would let two servers use the same port
                    listener.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
                else:
                    listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                listener.bind((address, self.port))
                listener.listen(5)
                listener.setblocking(False)
        except OSError:
            self._close_listeners()
            raise
        self.thread = threading.Thread(target=self._accept_players, daemon=True)
        self.thread.start()
        print(f"Server listening on port {self.port} of {', '.join(self.addresses)}")

    def stop(self):
        """Disconnect everybody and free the port."""
        self.stopping.set()
        if self.thread is not None:
            self.thread.join()
        with self.lock:
            connections = list(self.open_connections)
        for connection in connections:
            self._dismiss(connection, "The host stopped the game.")
        for connection in connections:
            connection.thread.join(timeout=1)
        print("Server stopped.")

    def status(self):
        """(number of players at the current table, "waiting", "playing" or "over")"""
        with self.lock:
            if self.table is None:
                return 0, "waiting"
            state = "over" if self.table.is_over() else "playing" if self.table.started else "waiting"
            return len(self.table.connections), state

    def _close_listeners(self):
        for listener in self.listeners:
            listener.close()
        self.listeners = []

    def _accept_players(self):
        while not self.stopping.is_set():
            for listener in select.select(self.listeners, [], [], 0.2)[0]:
                try:
                    client_socket, addr = listener.accept()
                    client_socket.setblocking(True)
                    self._add_player(client_socket, addr)
                except OSError as e:
                    print(f"Failed connection attempt: {e}")
        self._close_listeners()

    def _add_player(self, client_socket, addr):
        with self.lock:
            if self.table is None or self.table.is_over():
                self.table = Table()
            table = self.table
            player = next((p for p in PLAYERS if p not in table.connections), None)
            connection = LineConnection(
                client_socket,
                # Game logic can block (ask_for_target waits for the client's answer), so it runs in
                # its own thread and the connection keeps reading, which is how that answer arrives.
                lambda data: threading.Thread(target=self._handle, args=(table, player, data), daemon=True).start(),
                lambda: self._player_left(table, player, connection))
            self.open_connections.add(connection)
            if player is not None:
                table.connections[player] = connection
                connection.send({"action": "assign_player", "player": player, "version": VERSION})
            connection.start()
        if player is None:
            print(f"Refusing {addr}: the game already has two players.")
            self._dismiss(connection, "This game already has two players.")
        else:
            print(f"{player} connected from {addr}")

    @staticmethod
    def _dismiss(connection, reason):
        connection.send({"action": "closed", "reason": reason})
        connection.close()  # what is queued is still sent

    def _player_left(self, table, player, connection):
        """Called in the connection's thread when it ends, whoever ended it."""
        with self.lock:
            self.open_connections.discard(connection)
            if player is None or self.stopping.is_set():
                return
            print(f"{player} has disconnected.")
            if not table.started:
                # Their seat is free again; the other player can keep waiting
                del table.connections[player]
                table.decks.pop(player, None)
                return
            if table.is_over():
                return  # the other player may still be looking at the result
            others = [other for other in table.connections.values()
                      if other is not connection and other in self.open_connections]
            if self.table is table:
                self.table = None
        for other in others:
            self._dismiss(other, "Your opponent left the game.")

    def _handle(self, table, player, data):
        print(f"Received from {player}: {data}")
        try:
            if data["action"] == "deck":
                self._choose_deck(table, player, data.get("name"), data.get("cards"))
            elif table.game is None:
                print(f"Ignoring {data['action']} from {player}: the game has not started")
            elif data["action"] in LOCK_FREE_ACTIONS:
                table.game.act_on(data, player)
            else:
                with table.game_lock:
                    table.game.act_on(data, player)
        except Exception:
            # One print call, so the traceback is not interleaved with other threads' output
            print(f"Error while handling {data} from {player}:\n{traceback.format_exc()}", flush=True)

    def _choose_deck(self, table, player, name, cards):
        """Start the game once both players have sent a valid deck."""
        problem = deck_problem(name, cards)
        with self.lock:
            if table.started or player not in table.connections:
                return
            if problem is not None:
                table.connections[player].send({"action": "deck_refused", "reason": problem})
                return
            table.decks[player] = (name, cards)
            if len(table.decks) < len(PLAYERS):
                table.connections[player].send({"action": "message", "text": "Waiting for your opponent..."})
                return
            table.started = True
            outboxes = {p: connection.outbox for p, connection in table.connections.items()}
        with table.game_lock:
            game = GOALGame()
            for p in PLAYERS:
                game.fill_deck(p, *table.decks[p])
            game.started = True
            table.game = game
            game.start_game({p: p for p in PLAYERS}, outboxes)


def main():
    parser = argparse.ArgumentParser(description="Run the GOAL game server without the menu.")
    parser.add_argument("--local", action="store_true", help="for this computer only, without Tailscale")
    parser.add_argument("--port", type=int, default=PORT, help=f"port to listen on (default: {PORT})")
    args = parser.parse_args()
    try:
        addresses = [LOCAL_ADDRESS] if args.local else [LOCAL_ADDRESS, own_address()]
        server = Server(addresses, args.port)
        server.start()
    except TailscaleError as e:
        print(f"{e} To play on this computer only, use --local.")
        return
    except OSError as e:
        print(f"Can't use port {args.port} ({e}). Is another game already hosted on this computer?")
        return
    try:
        while True:
            server.thread.join(1)
    except KeyboardInterrupt:
        server.stop()


if __name__ == "__main__":
    main()
