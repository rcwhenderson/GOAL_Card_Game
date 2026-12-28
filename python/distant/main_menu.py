"""The window to start everything from: host or join a game, play on one computer, build decks.

This is also the start of the double-click app, which has a single program for everything: the
first argument says which window to open ("client" or "decks"), the menu if there is none.

The server runs inside this program. Each game window, and the deck builder, is a program of its
own, because the fonts and styles of the board can only serve one window at a time.
"""
import json
import os
import subprocess
import sys
import time
from tkinter import *
from decks import SETTINGS_FILE, deck_problem, load_decks, remove_codes
from dialogs import ask, inform
from host import LOCAL_ADDRESS, PORT, Server
from tailscale import TailscaleError, other_computers, own_address
from version import VERSION
from tools import ERROR, LINE, OWN, apply_theme, dict_ID_color, enable_button
from emblems import Emblem

import create_deck
import main_client

REFRESH_MS = 500
TITLE = "GOAL: The Card Game"


def load_settings():
    try:
        with open(SETTINGS_FILE, "r") as file:
            settings = json.load(file)
        return settings if isinstance(settings, dict) else {}
    except (OSError, ValueError):
        return {}


def save_settings(settings):
    try:
        with open(SETTINGS_FILE, "w") as file:
            json.dump(settings, file, indent=4)
    except OSError as e:
        print(f"Could not save the settings: {e}")  # only means the last host is not remembered


def open_window(which, *arguments):
    """Open another window of the game ("client" or "decks") in its own program."""
    command = [sys.executable] if getattr(sys, "frozen", False) else [sys.executable, os.path.abspath(__file__)]
    # The variable tells the app that it is a new program, not a part of this one
    return subprocess.Popen([*command, which, *arguments], env={**os.environ, "PYINSTALLER_RESET_ENVIRONMENT": "1"})


class MainMenu:
    def __init__(self, port=PORT):
        self.port = port
        self.server = None
        self.local_windows = []  # both players' windows, when playing on this computer only
        self.root = Tk()
        self.root.title(TITLE)
        apply_theme(self.root)
        self.root.minsize(440, 540)
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        # Everything is inside white lines, like on the board
        self.frame = Frame(self.root, background=OWN, highlightthickness=4, highlightbackground=LINE, highlightcolor=LINE)
        self.frame.grid(row=0, column=0, sticky=(N, S, E, W), padx=12, pady=12)
        self.frame.columnconfigure(0, weight=1)
        self.frame.rowconfigure(7, weight=1)
        self.root.protocol("WM_DELETE_WINDOW", self.quit)

        Label(self.frame, text="GOAL", font=("Arial", 40, "bold"), background=OWN).grid(row=0, pady=(20, 0))
        Label(self.frame, text=f"The Card Game - version {VERSION}", font=("Arial", 13), background=OWN).grid(row=1)
        emblems = Frame(self.frame, background=OWN)
        emblems.grid(row=2, pady=15)
        for column, (identity, color) in enumerate(dict_ID_color.items()):
            emblem = Emblem(emblems, identity, color, OWN, height=44)
            emblem.configure(width=52)
            emblem.grid(row=0, column=column, padx=5)
        self.host_button = self.add_button(3, "Host a game", self.host_game)
        self.join_button = self.add_button(4, "Join a game", self.join_game)
        self.local_button = self.add_button(5, "Play on this computer", self.play_locally)
        self.add_button(6, "Deck builder", lambda: open_window("decks"))
        self.status = Label(self.frame, text="", font=("Arial", 11), background=OWN, wraplength=380)
        self.status.grid(row=7, pady=10, padx=20)
        self.stop_button = Button(self.frame, text="Stop the game", font=("Arial", 11), command=self.ask_to_stop)
        self.stop_button.grid(row=8, pady=(0, 20))
        self.refresh()

    def add_button(self, row, text, command):
        button = Button(self.frame, text=text, font=("Arial", 14, "bold"), command=command)
        button.grid(row=row, padx=40, pady=5, sticky=(E, W))
        return button

    # Hosting

    def start_server(self, addresses):
        server = Server(addresses, self.port)
        try:
            server.start()
        except OSError as e:
            inform(self.root, "Game not started", f"The game could not be started ({e}).\n\n"
                   "Is another game already hosted on this computer?")
            return False
        self.server = server
        return True

    def open_game_window(self):
        return open_window("client", f"--port={self.port}")

    def host_game(self):
        if self.server is None:
            try:
                addresses = [LOCAL_ADDRESS, own_address()]
            except TailscaleError as e:
                inform(self.root, "Game not started", str(e))
                return
            if not self.start_server(addresses):
                return
        self.open_game_window()
        self.update_widgets()

    def play_locally(self):
        if self.start_server([LOCAL_ADDRESS]):
            self.local_windows = [self.open_game_window(), self.open_game_window()]
            self.update_widgets()

    def game_in_progress(self):
        return self.server is not None and self.server.status()[1] == "playing"

    def ask_to_stop(self):
        if not self.game_in_progress() or ask(self.root, "Stop the game", "A game is being played. Stop it?", "Stop it"):
            self.stop_server()

    def stop_server(self):
        if self.server is not None:
            self.server.stop()
            self.server = None
            self.local_windows = []
        self.update_widgets()

    def quit(self):
        if not self.game_in_progress() or ask(self.root, "Quit", "A game is being played. Stop it and quit?", "Stop and quit"):
            self.stop_server()
            self.root.destroy()

    # What is displayed

    def refresh(self):
        if self.local_windows and all(window.poll() is not None for window in self.local_windows):
            self.stop_server()  # both players closed their window
        self.update_widgets()
        self.root.after(REFRESH_MS, self.refresh)

    def update_widgets(self):
        hosting = self.server is not None
        local = bool(self.local_windows)
        self.host_button.configure(text="Open my game window" if hosting and not local else "Host a game")
        enable_button(self.host_button, not local)
        enable_button(self.join_button, not hosting)
        enable_button(self.local_button, not hosting)
        enable_button(self.stop_button, hosting)
        if not hosting:
            text = ""
        elif local:
            text = "Playing on this computer: one window for each player."
        else:
            n_players, state = self.server.status()
            text = {"waiting": f"Hosting on {self.server.addresses[-1]}. Players connected: {n_players} of 2.",
                    "playing": "Game in progress.",
                    "over": "Game over. Click Rematch in the game window to play again."}[state]
        self.status.configure(text=text)

    # Joining

    def join_game(self):
        try:
            computers, problem = other_computers(), ""
        except TailscaleError as e:
            computers, problem = [], str(e)
        settings = load_settings()
        last_host = settings.get("last_host", "")

        window = Toplevel(self.root)
        window.title("Join a game")
        window.transient(self.root)
        window.columnconfigure(0, weight=1)
        window.rowconfigure(1, weight=1)
        Label(window, text="Who is hosting?", font=("Arial", 14)).grid(row=0, padx=20, pady=(15, 5))
        listbox = Listbox(window, font=("Arial", 12), width=34, height=min(max(len(computers), 3), 12), exportselection=False)
        listbox.grid(row=1, padx=20, sticky=(N, S, E, W))
        for name, _, online in computers:
            listbox.insert(END, name if online else f"{name} (offline)")
            if not online:
                listbox.itemconfigure(END, foreground="grey")
        Label(window, text="Address, if it is not in the list:").grid(row=2, padx=20, pady=(10, 0))
        entry = Entry(window, font=("Arial", 12))
        entry.grid(row=3, padx=20, sticky=(E, W))
        error_label = Label(window, text=problem, foreground=ERROR, wraplength=320)
        error_label.grid(row=4, padx=20, pady=5)

        def select(event=None):
            """The entry always shows the address that will be used."""
            if listbox.curselection():
                entry.delete(0, END)
                entry.insert(0, computers[listbox.curselection()[0]][1])

        def join(event=None):
            address = entry.get().strip()
            if not address:
                error_label.configure(text="Pick a computer or type an address.")
                return
            save_settings({**settings, "last_host": address})
            window.destroy()
            open_window("client", f"--host={address}")

        # Start on the last host, or else on the first computer online
        addresses = [address for _, address, _ in computers]
        if last_host in addresses:
            listbox.selection_set(addresses.index(last_host))
        elif last_host:
            entry.insert(0, last_host)
        elif computers and computers[0][2]:
            listbox.selection_set(0)
        select()
        listbox.bind("<<ListboxSelect>>", select)
        listbox.bind("<Double-Button-1>", join)
        window.bind("<Return>", join)
        Button(window, text="Join", font=("Arial", 12), command=join).grid(row=5, pady=(5, 15))
        window.wait_visibility()
        window.grab_set()
        listbox.focus_set()


def self_test():
    """Used when the app is built: open the windows, and have two of them join a local game.
    Returns whether it worked, since an app without a terminal can't print."""
    decks = load_decks()
    if not decks or any(deck_problem(deck["name"], deck["cards"]) for deck in decks):
        return False
    builder = create_deck.DeckSelectionApp()
    builder.root.update()
    builder.root.destroy()
    menu = MainMenu(PORT + 1)  # a game can be open on this computer
    menu.play_locally()
    joined = False
    deadline = time.monotonic() + 60
    while not joined and time.monotonic() < deadline and menu.server is not None:
        menu.root.update()
        joined = menu.server.status()[0] == 2
        time.sleep(0.05)
    for window in menu.local_windows:
        window.terminate()
    menu.stop_server()
    menu.root.destroy()
    return joined


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else None
    if which == "client":
        main_client.main(sys.argv[2:])
    elif which == "decks":
        create_deck.main()
    elif which == "self-test":
        sys.exit(0 if self_test() else 1)
    else:
        remove_codes()  # before any other window reads the files
        MainMenu().root.mainloop()


if __name__ == "__main__":
    main()
