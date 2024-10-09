from defs import Player, Tactic, Gear, rare, pos, ID
import numpy as np
from card_effects import *
import random

dict_tactics = {}

############################################################################################
# WILDLIFE
############################################################################################

def effect_howling(step_given, itself, game):
    for card in game.friendly_field.cards:
        card.give_stats(1, 1)
def Howling():
    return Tactic(ID.wildlife, "Howling", rare.substitute, 1, "Give your players +1;+1", effect_howling, [])
dict_tactics["Howling"] = Howling

def effect_intimidation(step_given, itself, game):
    target_field = game.opposing_field if friendly(game, itself) else game.friendly_field
    target = until_target_in(game, [target_field], itself.owner)
    if target != None:
        target.give_stats(0, -3)
        if target.should_die():
            injure_step(game, [target])
def Intimidation():
    return Tactic(ID.wildlife, "Intimidation", rare.starter, 2, "Last chance, Give 0;-3 to an opposing player", effect_intimidation, [key.last_chance])
dict_tactics["Intimidation"] = Intimidation

def effect_fox_brilliance(step_given, itself, game):
    if itself.owner == "P1":
        game.two_goals_P1 = True
    else:
        game.two_goals_P2 = True
def Fox_Brilliance():
    return Tactic(ID.wildlife, "Fox Brilliance", rare.starter, 3, "If you score this round, score 2 goals", effect_fox_brilliance, [])
dict_tactics["Fox Brilliance"] = Fox_Brilliance 

############################################################################################
# HISTORICAL
############################################################################################


############################################################################################
# FANTASY
############################################################################################


############################################################################################
# FUTURISTIC
############################################################################################

def effect_nuclear_nomb(step_given, itself, game):
    all_cards = np.append(game.opposing_field.cards, game.friendly_field.cards)
    injure_step(game, all_cards)
def Nuclear_Bomb():
    return Tactic(ID.futuristic, "Nuclear Bomb", rare.starter, 6, "Injure all players (bench included)", effect_nuclear_nomb, [])
dict_tactics["Nuke Explosion"] = Nuclear_Bomb

############################################################################################
# MONSTRUOUS
############################################################################################
