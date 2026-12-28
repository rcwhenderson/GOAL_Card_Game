import json
import os
import re
import shutil
import sys
from collections import Counter
from define_cards import dict_wildlife, dict_historical, dict_fantasy, dict_futuristic, dict_monstrous, TOKENS
from tools import ID, rare

def find_data_folder():
    """Where decks, results and settings are. Full path: the game can be started from any folder."""
    if not getattr(sys, "frozen", False):
        return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # the project
    # Double-click app: a folder of the user, which stays when the app is replaced by a new version
    home = os.path.expanduser("~")
    if sys.platform == "win32":
        parent = os.environ.get("APPDATA") or home
    elif sys.platform == "darwin":
        parent = os.path.join(home, "Library", "Application Support")
    else:
        parent = os.environ.get("XDG_DATA_HOME") or os.path.join(home, ".local", "share")
    folder = os.path.join(parent, "GOAL")
    os.makedirs(folder, exist_ok=True)
    decks = os.path.join(folder, "decks.json")
    if not os.path.exists(decks):
        shutil.copyfile(os.path.join(sys._MEIPASS, "decks.json"), decks)  # first start: the decks of the app
    return folder


DATA_FOLDER = find_data_folder()
DECKS_FILE = os.path.join(DATA_FOLDER, "decks.json")
RESULTS_FILE = os.path.join(DATA_FOLDER, "game_results.json")
OLD_RESULTS_FILE = os.path.join(DATA_FOLDER, "game_results_old_names.json")  # copy made by remove_codes
TOURNAMENT_FILE = os.path.join(DATA_FOLDER, "tournament.json")
SETTINGS_FILE = os.path.join(DATA_FOLDER, "settings.json")  # of this computer only: not in git

DECK_SIZE = 30
N_IDENTITIES = 3
MIN_PER_IDENTITY = 5
MAX_COPIES = {rare.substitute: 3, rare.starter: 2, rare.star: 1}
MAX_NAME_LENGTH = 100

# Until version 1.2.0, names ended with a code of the identities, like _WIMOHI: see remove_codes
OLD_CODE = re.compile(r"(?<=.)(_(WI|HI|FA|FU|MO){3})+$")

dict_identities = {ID.wildlife: dict_wildlife, ID.historical: dict_historical, ID.fantasy: dict_fantasy,
                   ID.futuristic: dict_futuristic, ID.monstrous: dict_monstrous}

# Descriptions that take the most room on a card
LONGEST_TEXTS = sorted((card().descript for cards in dict_identities.values() for card in cards.values()), key=len)[-3:]


def load_decks():
    try:
        with open(DECKS_FILE, "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return []


def read_json(path):
    try:
        with open(path, "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return None


def write_json(path, data, **options):
    """Through another file, so that the old one stays whole if something goes wrong."""
    with open(path + ".tmp", "w") as file:
        json.dump(data, file, **options)
    os.replace(path + ".tmp", path)


def remove_codes():
    """Remove the codes that names of decks had until version 1.2.0, from every saved file. Decks that
    only had a different code get a number. Does nothing once it is done."""
    try:
        decks, results, tournament = (read_json(path) for path in (DECKS_FILE, RESULTS_FILE, TOURNAMENT_FILE))
        new_names = {}
        used = {deck["name"] for deck in decks or [] if not OLD_CODE.search(deck["name"])}
        for deck in decks or []:
            old = deck["name"]
            if OLD_CODE.search(old) and old not in new_names:
                short = name = OLD_CODE.sub("", old)
                number = 2
                while name in used:
                    name = f"{short} {number}"
                    number += 1
                used.add(name)
                new_names[old] = name

        def rename(name):
            return new_names.get(name) or OLD_CODE.sub("", name)

        # The decks last: if this is interrupted, the next start still knows the new names
        if results and any(rename(game[side]) != game[side] for game in results for side in ("deck_P1", "deck_P2")):
            if not os.path.exists(OLD_RESULTS_FILE):
                shutil.copyfile(RESULTS_FILE, OLD_RESULTS_FILE)
            write_json(RESULTS_FILE, [{**game, "deck_P1": rename(game["deck_P1"]), "deck_P2": rename(game["deck_P2"])} for game in results])
        if tournament and any(rename(name) != name for name in tournament["decks"]):
            write_json(TOURNAMENT_FILE, {**tournament, "decks": [rename(name) for name in tournament["decks"]]}, indent=1)
        if new_names:
            write_json(DECKS_FILE, [{**deck, "name": rename(deck["name"])} for deck in decks], indent=4)
    except (OSError, ValueError, KeyError, TypeError) as e:
        print(f"Could not remove the codes from the names of the decks: {e}")  # they still work with them


def deck_identities(cards):
    """The identities of a deck, the one with the most cards first: main, secondary, then splash."""
    return [identity for identity, _ in Counter(card[0] for card in cards).most_common()]


def deck_problem(name, cards):
    """Why this deck can't be played, or None if it follows the rules.

    The server also uses it on what the other computer sends, so nothing is assumed about the types.
    """
    if not isinstance(name, str) or not 0 < len(name) <= MAX_NAME_LENGTH:
        return "The deck has no valid name."
    if not isinstance(cards, list) or len(cards) != DECK_SIZE:
        return f"A deck must have exactly {DECK_SIZE} cards."
    copies = Counter()
    for card in cards:
        if not (isinstance(card, (list, tuple)) and len(card) == 2 and all(isinstance(text, str) for text in card)):
            return "The deck is damaged."
        identity, card_name = card
        if card_name not in dict_identities.get(identity, {}):
            return f"Unknown card: {card_name}. Do both players have the same version of the game?"
        if card_name in TOKENS:
            return f"{card_name} can't be put in a deck: it is only created by another card."
        copies[identity, card_name] += 1
    for (identity, card_name), number in copies.items():
        limit = MAX_COPIES[dict_identities[identity][card_name]().rare]
        if number > limit:
            return f"Too many copies of {card_name}: {number}, the maximum is {limit}."
    per_identity = Counter(identity for identity, _ in cards)
    if len(per_identity) != N_IDENTITIES or min(per_identity.values()) < MIN_PER_IDENTITY:
        return f"A deck must mix {N_IDENTITIES} identities, with at least {MIN_PER_IDENTITY} cards from each."
    return None
