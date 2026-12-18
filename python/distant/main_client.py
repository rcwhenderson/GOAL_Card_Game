import argparse
import socket
import ssl
import queue
import traceback
from tkinter import messagebox
from gameboard import Gameboard
from tools import initialize
from connection import LineConnection

HOST = '127.0.0.1'
PORT = 12345
POLL_MS = 10  # how often the Tk main loop checks for server messages


def process_inbox(root, gameboard, inbox):
    """Runs in the Tk main thread every POLL_MS and applies the waiting server messages.

    Tkinter must only be touched from the main thread, so the connection thread never calls
    the Gameboard: it only fills the inbox.
    """
    gameboard.paused = False
    while not gameboard.paused:
        try:
            instruction = inbox.get_nowait()
        except queue.Empty:
            break
        if instruction["action"] == "_disconnected":
            print("Server disconnected.")
            messagebox.showinfo("Disconnected", "The server has disconnected. The application will now close.")
            root.quit()
            return
        print(f"Received from server: {instruction}")
        try:
            gameboard.act_on(instruction)
        except Exception:
            print(f"Error while handling {instruction}:\n{traceback.format_exc()}")
        if gameboard.pause_ms > 0:
            gameboard.paused = True  # let an animation finish before applying what follows
    delay, gameboard.pause_ms = gameboard.pause_ms or POLL_MS, 0
    root.after(delay, process_inbox, root, gameboard, inbox)


def main():
    parser = argparse.ArgumentParser(description="Join a GOAL game.")
    parser.add_argument("--host", default=HOST,
                        help="address of the computer running host.py (default: this computer)")
    parser.add_argument("--port", type=int, default=PORT, help=f"port of the server (default: {PORT})")
    args = parser.parse_args()

    context = ssl.create_default_context(ssl.Purpose.SERVER_AUTH)
    context.load_verify_locations('server_cert.pem')

    print(f"Attempting to connect to {args.host}:{args.port}...")
    try:
        raw_socket = socket.create_connection((args.host, args.port), timeout=10)
    except OSError as e:
        print(f"Could not reach {args.host}:{args.port} ({e}). Is host.py running there, "
              "and are both computers connected to Tailscale?")
        return
    raw_socket.settimeout(None)
    try:
        secure_client_socket = context.wrap_socket(raw_socket, server_hostname=args.host)
    except ssl.SSLCertVerificationError as e:
        print(f"The server's certificate was refused ({e.verify_message}). Pull the latest server_cert.pem; "
              f"if that does not help, the host must run make_cert.sh with {args.host} and commit the result.")
        raw_socket.close()
        return
    print("Connected securely to the server.")

    inbox = queue.Queue()
    connection = LineConnection(secure_client_socket, inbox.put, lambda: inbox.put({"action": "_disconnected"}))
    try:
        first_message = connection.receive_one()
        if first_message is None:
            print("The server closed the connection (is the game already full?).")
            return
        player = first_message["player"]
        print(f"Assigned player role: {player}")

        root, content, screen_width, screen_height = initialize()
        root.title(f"GOAL: The Card Game - {player}")

        connection.start()
        gameboard = Gameboard(root, content, screen_width, screen_height, connection, player)
        root.after(POLL_MS, process_inbox, root, gameboard, inbox)

        root.mainloop()
    finally:
        connection.close()
        print("Connection closed.")


if __name__ == "__main__":
    main()
