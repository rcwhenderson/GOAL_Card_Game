import json
import os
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
SETTINGS_FILE = os.path.join(DATA_FOLDER, "settings.json")  # of this computer only: not in git

DECK_SIZE = 30
N_IDENTITIES = 3
MIN_PER_IDENTITY = 5
MAX_COPIES = {rare.substitute: 3, rare.starter: 2, rare.star: 1}
MAX_NAME_LENGTH = 100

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
