import argparse
import socket
import ssl
import threading
import select
import traceback
from game import GOALGame
from connection import LineConnection, Outbox

HOST = '0.0.0.0'  # every network interface, so players on other computers can join
PORT = 12345
MAX_CONNECTIONS = 2

# Actions that must not wait for game_lock. "target" answers an ask_for_target, and the
# thread asking holds game_lock while it waits, so taking the lock here would deadlock.
# "chose_card_to_play" is the same for cards that make you pick from a list (Lord Demonos...).
# The other two only read state.
LOCK_FREE_ACTIONS = {"target", "chose_card_to_play", "show_button", "get_deck_size"}

connection_lock = threading.Lock()
game_lock = threading.RLock()
running = threading.Event()
running.set()

client_queues = {}  # addr -> outgoing queue of JSON strings (Game.send puts messages here)
dict_addr = {}
connections = []

Game = GOALGame()
Game.dict_addr = dict_addr
Game.dict_queues = client_queues


def maybe_start_game():
    """Start the game once both players have sent a deck. Call with game_lock held."""
    if not Game.started and len(Game.P1_Deck) > 0 and len(Game.P2_Deck) > 0:
        Game.started = True
        Game.start_game(dict_addr, client_queues)


def run_action(data, player):
    try:
        if data["action"] in LOCK_FREE_ACTIONS:
            Game.act_on(data, player)
        else:
            with game_lock:
                Game.act_on(data, player)
                if data["action"] == "deck_name":
                    maybe_start_game()
    except Exception:
        # One print call, so the traceback is not interleaved with other threads' output
        print(f"Error while handling {data} from {player}:\n{traceback.format_exc()}", flush=True)


def add_client(client_socket, addr):
    with connection_lock:
        player = "Player 1" if "Player 1" not in dict_addr else "Player 2"
        client_queues[addr] = Outbox()
        dict_addr[player] = addr

    def on_message(data):
        print(f"Received from {player}: {data}")
        # Game logic can block (ask_for_target waits for the client's answer), so it runs in
        # its own thread and the connection keeps reading, which is how that answer arrives.
        threading.Thread(target=run_action, args=(data, player), daemon=True).start()

    def on_close():
        print(f"{player} ({addr}) has disconnected.")
        shutdown_server()

    connection = LineConnection(client_socket, on_message, on_close, outbox=client_queues[addr])
    with connection_lock:
        connections.append(connection)
    connection.send({"action": "assign_player", "player": player})
    connection.start()
    print(f"{player} connected from {addr}. Active connections: {len(connections)}")


def shutdown_server():
    """Disconnect all clients and stop the server."""
    running.clear()
    with connection_lock:
        for connection in connections:
            connection.close()


def main():
    parser = argparse.ArgumentParser(description="Run the GOAL game server.")
    parser.add_argument("--host", default=HOST,
                        help="address to listen on (default: all interfaces; 127.0.0.1 for this computer only)")
    parser.add_argument("--port", type=int, default=PORT, help=f"port to listen on (default: {PORT})")
    args = parser.parse_args()

    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(certfile="server_cert.pem", keyfile="server_key.pem")

    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((args.host, args.port))
    server_socket.listen(5)
    secure_socket = context.wrap_socket(server_socket, server_side=True)
    print(f"Server listening on {args.host}:{args.port}")

    while running.is_set():
        readable, _, _ = select.select([secure_socket], [], [], 1)
        if not readable:
            continue
        try:
            client_socket, addr = secure_socket.accept()
        except OSError as e:
            print(f"Failed connection attempt: {e}")
            continue
        with connection_lock:
            full = len(connections) >= MAX_CONNECTIONS
        if full:
            print(f"Refusing {addr}: the game already has {MAX_CONNECTIONS} players.")
            client_socket.close()
            continue
        add_client(client_socket, addr)

    secure_socket.close()
    for connection in connections:
        connection.thread.join(timeout=2)
    print("Server shutdown complete.")


if __name__ == "__main__":
    main()
