from defs import Player, Tactic, Gear, rare, pos, ID, key
import numpy as np
from card_effects import *
import random

dict_players = {}

############################################################################################
# WILDLIFE
############################################################################################

def effect_cool_ant(step_given, itself, game):
    player = game.friendly_player if friendly(game, itself) else game.opposing_player
    if step_given == step.entrance:
        summon(game, player, dict_players["Ant"](), position=pos.attack)
    check_keywords(step_given, itself, game)
def Cool_Ant():
    return Player(ID.wildlife, "Cool Ant", rare.substitute, 1, 1, 0, "Entrance: Summon a 1;0 Ant (ATK)", effect_cool_ant, [])
dict_players["Cool Ant"] = Cool_Ant

def effect_ant(step_given, itself, game):
    check_keywords(step_given, itself, game)
def Ant():
    return Player(ID.wildlife, "Ant", rare.substitute, 1, 1, 0, "", effect_ant, [])
dict_players["Ant"] = Ant

def effect_wild_boar(step_given, itself, game):
    check_keywords(step_given, itself, game)
def Wild_Boar():
    return Player(ID.wildlife, "Wild Boar", rare.substitute, 2, 3, 1, "", effect_wild_boar, [])
dict_players["Wild Boar"] = Wild_Boar

def effect_starving_heya(step_given, itself, game):
    player = game.friendly_player if friendly(game, itself) else game.opposing_player
    n_place_in_hand = 7 - game.friendly_hand.size if friendly(game, itself) else 7 - game.opposing_hand.size
    if step_given == step.entrance:
        for n in range(n_place_in_hand):
            summon(game, player, dict_players["Hyena"](), position=pos.attack)
    check_keywords(step_given, itself, game)
def Starving_Heya():
    return Player(ID.wildlife, "Starving Heya", rare.star, 6, 2, 2, "Entrance: Summon a 2;0 Hyena (ATK) for each empty place in hand", effect_starving_heya, [])
dict_players["Starving Heya"] = Starving_Heya

def effect_hyena(step_given, itself, game):
    check_keywords(step_given, itself, game)
def Hyena():
    return Player(ID.wildlife, "Hyena", rare.substitute, 2, 2, 0, "", effect_hyena, [])
dict_players["Hyena"] = Hyena

def effect_pack_hyena(step_given, itself, game):
    if step_given == step.entrance:
        n_attackers = len([card for card in game.friendly_field.cards if card.position == pos.attack]) if friendly(game, itself) else len([card for card in game.opposing_field.cards if card.position == pos.attack])
        itself.attack += n_attackers
    check_keywords(step_given, itself, game)
def Pack_Hyena():
    return Player(ID.wildlife, "Pack Hyena", rare.starter, 4, 3, 3, "Entrance: Gain +1/+0 for each of your attacking players", effect_pack_hyena, [])
dict_players["Pack Hyena"] = Pack_Hyena

def effect_fast_rabbit(step_given, itself, game):
    check_keywords(step_given, itself, game)
def Fast_Rabbit():
    return Player(ID.wildlife, "Fast Rabbit", rare.substitute, 1, 1, 1, "Speed", effect_fast_rabbit, [key.speed])
dict_players["Fast Rabbit"] = Fast_Rabbit

def effect_queen_bee(step_given, itself, game):
    if step_given == step.entrance:
        (target_deck, target_bench) = (game.friendly_deck, game.friendly_bench) if itself.owner == game.friendly_player else (game.opposing_deck, game.opposing_bench)
        for i in range(target_bench.size):
            target_deck.draw()
    check_keywords(step_given, itself, game)
def Queen_Bee():
    return Player(ID.wildlife, "Queen Bee", rare.starter, 2, 2, 1, "Entrance: Draw a card for each player on your bench", effect_queen_bee, [])
dict_players["Queen Bee"] = Queen_Bee

############################################################################################
# HISTORICAL
############################################################################################

def effect_nepolaon(step_given, itself, game):
    player = game.friendly_player if friendly(game, itself) else game.opposing_player
    if step_given == step.entrance:
        for n in range(game.n_cards_played_this_turn - 1):
            summon(game, player, dict_players["Musketeer"](), position=pos.attack)
def Nepolaon():
    return Player(ID.historical, "Nepolaon", rare.star, 2, 1, 1, "Entrance: Summon a 1;1 Musketeer (ATK) for each other card you played this turn", effect_nepolaon, [])
dict_players["Nepolaon"] = Nepolaon

def effect_musketeer(step_given, itself, game):
    return
def Musketeer():
    return Player(ID.historical, "Musketeer", rare.substitute, 1, 1, 1, "", effect_musketeer, [])
dict_players["Musketeer"] = Musketeer

############################################################################################
# FANTASY
############################################################################################

def effect_elise_ice_princess(step_given, itself, game):
    if step_given == step.entrance:
        target_field = game.friendly_field if friendly(game, itself) else game.opposing_field
        for card in target_field.cards:
            if card.position == pos.defense:
                card.give_stats(0, 2)
def Elise_Ice_Princess():
    return Player(ID.fantasy, "Elise, Ice Princess", rare.star, 6, 5, 5, "Entrance: Give 0/+2 to your players in defence position", effect_elise_ice_princess, [])
dict_players["Elise, Ice Princess"] = Elise_Ice_Princess

############################################################################################
# FUTURISTIC
############################################################################################

def effect_acid_blob(step_given, itself, game):
    player = game.friendly_player if friendly(game, itself) else game.opposing_player
    if step_given == step.injury:
        target_field = game.opposing_field if friendly(game, itself) else game.friendly_field
        if player == game.friendly_player:
            if game.opposing_field.size > 0:
                injure_step(game, [game.opposing_field.cards[random.randint(0, game.opposing_field.size - 1)]])
        else:
            if game.friendly_field.size > 0:
                injure_step(game, [game.friendly_field.cards[random.randint(0, game.friendly_field.size - 1)]])
def Acid_Blob():
    return Player(ID.futuristic, "Acid Blob", rare.starter, 3, 1, 2, "Injury: Injure a random opposing player", effect_acid_blob, [])
dict_players["Acid Blob"] = Acid_Blob

############################################################################################
# MONSTRUOUS
############################################################################################

def effect_two_sided_amalgam(step_given, itself, game):
    player = game.friendly_player if friendly(game, itself) else game.opposing_player
    if step_given == step.injury:
        other_side = summon(game, player, dict_players["Other Side"](), position=pos.defense)
def Two_Sided_Amalgam():
    return Player(ID.monstruous, "Two-Sided Amalgam", rare.substitute, 2, 2, 0, "Injury: Summon a 0;2 Other Side (DEF)", effect_two_sided_amalgam, [])
dict_players["Two-Sided Amalgam"] = Two_Sided_Amalgam

def effect_other_side(step_given, itself, game):
    return
def Other_Side():
    return Player(ID.monstruous, "Other Side", rare.substitute, 2, 0, 2, "", effect_other_side, [])
dict_players["Other Side"] = Other_Side