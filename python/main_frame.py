from tkinter import *
from tkinter import ttk
import numpy as np
from defs import Player, Tactic, Gear, rare, pos, ID, configure_style, Game
from all_cards import *
from decks import *
import json
from decks_graphic import dict_dicts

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
with open("/home/henderson/Documents/GOAL_Card_Game/decks.json", "r") as file:
    all_decks = json.load(file)
name_deck_P1 = "Aggro_WIMOHI"
# name_deck_P2 = "Control_FUFAMO"
name_deck_P2 = "Exile_MOHIWI"
deck_names_P1 = [deck for deck in all_decks if deck["name"] == name_deck_P1][0]
deck_names_P2 = [deck for deck in all_decks if deck["name"] == name_deck_P2][0]
deck_P1 = []
deck_P2 = []
for card_name in deck_names_P1["cards"]:
    deck_P1.append(dict_dicts[card_name[0]][card_name[1]]())
for card_name in deck_names_P2["cards"]:
    deck_P2.append(dict_dicts[card_name[0]][card_name[1]]())
GOAL_game = Game(root, content, deck_P1, deck_P2)

# GOAL_game.add_card_in_holder(Two_Sided_Amalgam(), "P1")
# GOAL_game.friendly_deck.add_card(GOAL_game.card_holder[-1])
# GOAL_game.add_card_in_holder(Angry_Rhino(), "P1")
# GOAL_game.friendly_deck.add_card(GOAL_game.card_holder[-1])
# GOAL_game.add_card_in_holder(Second_Heart(), "P1")
# GOAL_game.friendly_deck.add_card(GOAL_game.card_holder[-1])
# GOAL_game.add_card_in_holder(Soul_Fog(), "P1")
# GOAL_game.friendly_deck.add_card(GOAL_game.card_holder[-1])
# GOAL_game.add_card_in_holder(Scared_Fairy(), "P1")
# GOAL_game.friendly_deck.add_card(GOAL_game.card_holder[-1])
# GOAL_game.add_card_in_holder(Magic_Mirror(), "P1")
# GOAL_game.friendly_deck.add_card(GOAL_game.card_holder[-1])
# GOAL_game.add_card_in_holder(Dark_Volume(), "P1")
# GOAL_game.friendly_deck.add_card(GOAL_game.card_holder[-1])
# GOAL_game.add_card_in_holder(Cool_Ant(), "P1")
# GOAL_game.friendly_deck.add_card(GOAL_game.card_holder[-1])
# GOAL_game.add_card_in_holder(Nepolaon(), "P1")
# GOAL_game.friendly_deck.add_card(GOAL_game.card_holder[-1])
# GOAL_game.add_card_in_holder(Cool_Ant(), "P1")
# GOAL_game.friendly_deck.add_card(GOAL_game.card_holder[-1])
# GOAL_game.add_card_in_holder(Elise_Ice_Princess(), "P1")
# GOAL_game.friendly_deck.add_card(GOAL_game.card_holder[-1])
# GOAL_game.add_card_in_holder(Cool_Ant(), "P1")
# GOAL_game.friendly_deck.add_card(GOAL_game.card_holder[-1])

# GOAL_game.add_card_in_holder(Cool_Ant(), "P2")
# GOAL_game.card_holder[-1].change_position(pos.attack)
# GOAL_game.opposing_field.add_card(GOAL_game.card_holder[-1])
# GOAL_game.add_card_in_holder(Ant(), "P2")
# GOAL_game.card_holder[-1].change_position(pos.attack)
# GOAL_game.opposing_field.add_card(GOAL_game.card_holder[-1])
# GOAL_game.add_card_in_holder(Acid_Blob(), "P2")
# GOAL_game.card_holder[-1].change_position(pos.attack)
# GOAL_game.opposing_field.add_card(GOAL_game.card_holder[-1])
# GOAL_game.add_card_in_holder(Mini_Desintegration(), "P2")
# GOAL_game.opposing_deck.add_card(GOAL_game.card_holder[-1])
# GOAL_game.add_card_in_holder(Actually_Fine(), "P2")
# GOAL_game.opposing_deck.add_card(GOAL_game.card_holder[-1])
# GOAL_game.add_card_in_holder(Cool_Ant(), "P1")
# GOAL_game.friendly_deck.add_card(GOAL_game.card_holder[-1])

root.mainloop()