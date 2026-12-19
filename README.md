This is the code for a visually simple version of GOAL: The Card Game

## Playing

Download the app for your system from the Releases page of this repository, then double-click it:

- **Windows**: `GOAL-Windows.exe`. If Windows says it protected your PC, click *More info*, then *Run anyway*.
- **Mac**: `GOAL-Mac-AppleSilicon.zip` (M1 or later) or `GOAL-Mac-Intel.zip`. Unzip it and open it once; if the
  Mac refuses, go to *System Settings > Privacy & Security* and click *Open Anyway*.
- **Linux**: `GOAL-Linux.tar.gz`. Extract it and open `GOAL`.

The warnings are there because the apps are not signed. In the menu:

- **Host a game**: your own game window opens, and the other player can join you.
- **Join a game**: pick the computer of the host in the list.
- **Play on this computer**: opens one window for each player.
- **Deck builder**: makes new decks and changes the saved ones.

To play from two computers, both must be connected to the same [Tailscale](https://tailscale.com)
network and have the same version of the game. Each player can use decks the other doesn't have.
Games are only reachable through Tailscale, which encrypts them.

The app keeps your decks (`decks.json`) and results in a folder that updates don't touch:
`%APPDATA%\GOAL` on Windows, `~/Library/Application Support/GOAL` on Mac, `~/.local/share/GOAL` on Linux.

## Running from the source code

You need Python 3.12 or later with Tkinter. Decks and results are then those of the project folder.

    pip install -r requirements.txt
    python python/distant/main_menu.py

## Publishing a new version

Change the number in `python/distant/version.py`, commit, then push a tag with the same number:

    git tag v1.0.1
    git push origin main v1.0.1

GitHub then builds and tests the apps, and adds them to the Releases page if they all work.
`python build_app.py` builds the app of your own system only.
