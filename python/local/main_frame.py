from tkinter import *
from tkinter import ttk
import numpy as np
from defs import Game
from card_tools import configure_style
from all_cards import *
import json
from decks_graphic import dict_dicts

if __name__ == "__main__":
    root = Tk()
    root.columnconfigure(0, weight=1)
    root.rowconfigure(0, weight=1)
    root.title("GOAL: The Card Game")
    style = ttk.Style()
    configure_style(style)
    content = ttk.Frame(root)
    content.grid(column=0, row=0, sticky=(N, S, E, W))
    content.columnconfigure(0, weight=1)
    content.rowconfigure(0, weight=1)
    content.rowconfigure(1, weight=1)
    content.rowconfigure(2, weight=1)
    with open("decks.json", "r") as file:
        all_decks = json.load(file)
    name_deck_1 = "Aggro_WIHIMO"
    # name_deck_1 = "Resuraggro_MOWIFU"
    # name_deck_2 = "Resurrect_FAMOFU"
    # name_deck_2 = "Control_FUFAMO"
    # name_deck_1 = "Combo_HIWIFA"
    # name_deck_1 = "Exile_MOHIWI"
    name_deck_2 = "Gears_HIFAFU"
    # name_deck_2 = "Ramp_FAHIFU"
    deck_names_P1 = [deck for deck in all_decks if deck["name"] == name_deck_1][0]
    deck_names_P2 = [deck for deck in all_decks if deck["name"] == name_deck_2][0]
    deck_P1 = []
    deck_P2 = []
    for card_name in deck_names_P1["cards"]:
        deck_P1.append(dict_dicts[card_name[0]][card_name[1]]())
    for card_name in deck_names_P2["cards"]:
        deck_P2.append(dict_dicts[card_name[0]][card_name[1]]())
    GOAL_game = Game(root, content, deck_P1, deck_P2, name_deck_1, name_deck_2, "2")

    root.mainloop()