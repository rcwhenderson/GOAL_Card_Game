from tkinter import *
from tkinter import ttk
import numpy as np
from defs import Player, Tactic, Gear, rare, pos, ID, configure_style, Game
from all_cards import *

dict_cards = {}
dict_cards.update(dict_players)
dict_cards.update(dict_tactics)
dict_cards.update(dict_gears)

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
GOAL_game = Game(root, content)

GOAL_game.add_card_in_holder(Two_Sided_Amalgam(), "P1")
GOAL_game.friendly_deck.add_card(GOAL_game.card_holder[-1])
GOAL_game.add_card_in_holder(Quiet_Cameleon(), "P1")
GOAL_game.friendly_deck.add_card(GOAL_game.card_holder[-1])
# GOAL_game.add_card_in_holder(Nuclear_Bomb(), "P1")
# GOAL_game.friendly_deck.add_card(GOAL_game.card_holder[-1])
GOAL_game.add_card_in_holder(Acid_Blob(), "P1")
GOAL_game.friendly_deck.add_card(GOAL_game.card_holder[-1])
GOAL_game.add_card_in_holder(Cool_Ant(), "P1")
GOAL_game.friendly_deck.add_card(GOAL_game.card_holder[-1])
GOAL_game.add_card_in_holder(Metal_Claw(), "P1")
GOAL_game.friendly_deck.add_card(GOAL_game.card_holder[-1])
GOAL_game.add_card_in_holder(Shining_Armor(), "P1")
GOAL_game.friendly_deck.add_card(GOAL_game.card_holder[-1])
GOAL_game.add_card_in_holder(Dark_Volume(), "P1")
GOAL_game.friendly_deck.add_card(GOAL_game.card_holder[-1])
GOAL_game.add_card_in_holder(Cool_Ant(), "P1")
GOAL_game.friendly_deck.add_card(GOAL_game.card_holder[-1])
GOAL_game.add_card_in_holder(Nepolaon(), "P1")
GOAL_game.friendly_deck.add_card(GOAL_game.card_holder[-1])
GOAL_game.add_card_in_holder(Cool_Ant(), "P1")
GOAL_game.friendly_deck.add_card(GOAL_game.card_holder[-1])
GOAL_game.add_card_in_holder(Elise_Ice_Princess(), "P1")
GOAL_game.friendly_deck.add_card(GOAL_game.card_holder[-1])
GOAL_game.add_card_in_holder(Cool_Ant(), "P1")
GOAL_game.friendly_deck.add_card(GOAL_game.card_holder[-1])

GOAL_game.add_card_in_holder(Cool_Ant(), "P2")
GOAL_game.card_holder[-1].change_position(pos.attack)
GOAL_game.opposing_field.add_card(GOAL_game.card_holder[-1])
GOAL_game.add_card_in_holder(Ant(), "P2")
GOAL_game.card_holder[-1].change_position(pos.attack)
GOAL_game.opposing_field.add_card(GOAL_game.card_holder[-1])
GOAL_game.add_card_in_holder(Acid_Blob(), "P2")
GOAL_game.card_holder[-1].change_position(pos.attack)
GOAL_game.opposing_field.add_card(GOAL_game.card_holder[-1])


root.mainloop()