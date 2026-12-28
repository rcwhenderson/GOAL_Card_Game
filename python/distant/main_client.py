import argparse
import socket
import queue
import traceback
from tkinter import Label, Tk, TclError
from dialogs import inform
from gameboard import Gameboard
from tools import apply_theme, initialize, reset_fonts
from connection import LineConnection
from version import VERSION

HOST = '127.0.0.1'
PORT = 12345
POLL_MS = 10  # how often the Tk main loop checks for server messages
CONNECT_SECONDS = 10


def show_error(text):
    """Show a message when there is no game window (the game may have been started without a terminal)."""
    print(text)
    root = Tk()
    root.withdraw()
    root.title("GOAL: The Card Game")
    apply_theme(root)
    inform(root, "GOAL: The Card Game", text)
    root.destroy()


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
        if instruction["action"] in ("closed", "_disconnected"):
            reason = instruction.get("reason", "The connection to the host was lost.")
            print(f"Disconnected: {reason}")
            if not gameboard.game_over:  # otherwise the result stays on screen
                inform(root, "Disconnected", f"{reason}\nThis window will now close.")
                root.quit()
            return
        print(f"Received from server: {instruction}")
        try:
            gameboard.act_on(instruction)
        except Exception:
            print(f"Error while handling {instruction}:\n{traceback.format_exc()}")
        if gameboard.leaving:
            root.quit()
            return
        if gameboard.pause_ms > 0:
            gameboard.paused = True  # let an animation finish before applying what follows
    delay, gameboard.pause_ms = gameboard.pause_ms or POLL_MS, 0
    root.after(delay, process_inbox, root, gameboard, inbox)


def version_problem(host_version):
    """Who needs to update, or None if both players have the same version."""
    if host_version == VERSION:
        return None
    def numbers(version):
        return [int(number) for number in version.split(".")]
    try:
        host_is_older = host_version is None or numbers(host_version) < numbers(VERSION)
    except (AttributeError, ValueError):
        host_is_older = False
    who = "The host needs" if host_is_older else "You need"
    return (f"You have version {VERSION} of the game and the host has {host_version or 'an older one'}.\n\n"
            f"{who} to download the latest version.")


def connect(host, port):
    """Join the server: (connection, inbox, player), or None after telling the player what went wrong."""
    print(f"Attempting to connect to {host}:{port}...")
    waiting = Tk()
    waiting.title("GOAL: The Card Game")
    apply_theme(waiting)
    Label(waiting, text=f"Connecting to {host}...", font=("Arial", 14)).pack(padx=40, pady=30)
    waiting.update()  # displayed now: connecting blocks this program
    try:
        sock = socket.create_connection((host, port), timeout=CONNECT_SECONDS)
        waiting.destroy()
    except OSError as e:
        waiting.destroy()
        show_error(f"Could not reach {host} ({e}).\n\nHas the host clicked \"Host a game\", "
                   "and are both computers connected to Tailscale?")
        return None
    inbox = queue.Queue()
    connection = LineConnection(sock, inbox.put, lambda: inbox.put({"action": "_disconnected"}))
    try:
        first_message = connection.receive_one()  # the timeout of the socket still applies
        if first_message is None or first_message["action"] != "assign_player":
            show_error((first_message or {}).get("reason", "The host closed the connection."))
            connection.close()
            return None
        player = first_message["player"]
        problem = version_problem(first_message.get("version"))
        if problem is not None:
            show_error(problem)
            connection.close()
            return None
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        show_error(f"{host} answered, but not like a GOAL game. Do both players have the same version?")
        connection.close()
        return None
    sock.settimeout(None)
    return connection, inbox, player


def play(host, port):
    """Play one game. True if the player wants a rematch."""
    joined = connect(host, port)
    if joined is None:
        return False
    connection, inbox, player = joined
    print(f"Assigned player role: {player}")
    reset_fonts()
    root, content, screen_width, screen_height = initialize()
    try:
        root.title(f"GOAL: The Card Game - {player}")
        connection.start()
        gameboard = Gameboard(root, content, screen_width, screen_height, connection, player)
        if gameboard.leaving:
            return False
        root.after(POLL_MS, process_inbox, root, gameboard, inbox)
        root.mainloop()
        return gameboard.rematch
    finally:
        connection.close()
        connection.thread.join(timeout=1)  # let the server know before the program ends
        try:
            root.destroy()
        except TclError:
            pass  # the window was closed by the player
        print("Connection closed.")


def main(arguments=None):
    parser = argparse.ArgumentParser(description="Join a GOAL game without the menu.")
    parser.add_argument("--host", default=HOST, help="address of the host (default: this computer)")
    parser.add_argument("--port", type=int, default=PORT, help=f"port of the server (default: {PORT})")
    args = parser.parse_args(arguments)
    while play(args.host, args.port):
        pass


if __name__ == "__main__":
    main()
