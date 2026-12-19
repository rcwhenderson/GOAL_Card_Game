This is the code for a visually simple version of GOAL: The Card Game

## Playing

You need Python 3.12 or later with Tkinter, and `pip install numpy psutil`. Then start the menu:

    python python/distant/main_menu.py

- **Host a game**: your own game window opens, and the other player can join you.
- **Join a game**: pick the computer of the host in the list.
- **Play on this computer**: opens one window for each player.
- **Deck builder**: decks are saved in `decks.json`.

To play from two computers, both must be connected to the same [Tailscale](https://tailscale.com)
network and have the same version of the game. The host can use a deck the other player doesn't have,
and the other way around. Games are only reachable through Tailscale, which encrypts them.
