from defs import Player, Tactic, Gear, rare, pos, ID, key
import numpy as np
from card_tools import *
import random

dict_players = {}
dict_tactics = {}
dict_gears = {}

############################################################################################
# WILDLIFE
############################################################################################

# PLAYERS ##################################################################################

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
    if step_given == step.end_round:
        itself.give_stats(1, 0)
    check_keywords(step_given, itself, game)
def Wild_Boar():
    return Player(ID.wildlife, "Wild Boar", rare.substitute, 2, 2, 1, "Gains +1/0 at the end of each round", effect_wild_boar, [])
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

def effect_raging_badger(step_given, itself, game):
    check_keywords(step_given, itself, game)
def Raging_Badger():
    return Player(ID.wildlife, "Raging Badger", rare.substitute, 3, 5, 0, "Last chance", effect_raging_badger, [key.stuck_attack])
dict_players["Raging Badger"] = Raging_Badger

def effect_angry_rhino(step_given, itself, game):
    check_keywords(step_given, itself, game)
def Angry_Rhino():
    return Player(ID.wildlife, "Angry Rhino", rare.substitute, 4, 4, 3, "Last chance, Speed", effect_angry_rhino, [key.last_chance, key.speed])
dict_players["Angry Rhino"] = Angry_Rhino

def fish_out_of_water(step_given, itself, game):
    check_keywords(step_given, itself, game)
def Fish_Out_Of_Water():
    return Player(ID.wildlife, "Fish Out Of Water", rare.substitute, 0, 1, 0, "", fish_out_of_water, [])
dict_players["Fish Out Of Water"] = Fish_Out_Of_Water

def effect_quiet_cameleon(step_given, itself, game):
    check_keywords(step_given, itself, game)
def Quiet_Cameleon():
    return Player(ID.wildlife, "Quiet Cameleon", rare.substitute, 2, 2, 1, "Cannot be targeted as combat opponent", effect_quiet_cameleon, [key.untargetable_combat])
dict_players["Quiet Cameleon"] = Quiet_Cameleon

def effect_spitting_snook(step_given, itself, game):
    target_field = game.opposing_field if friendly(game, itself) else game.friendly_field
    if step_given == step.goal_scored:
        if target_field.size > 0:
            injure_step(game, [target_field.cards[random.randint(0, target_field.size - 1)]])
    check_keywords(step_given, itself, game)
def Spitting_Snook():
    return Player(ID.wildlife, "Spitting Snook", rare.star, 5, 5, 5, "When you score a goal, injure a random opposing player", effect_spitting_snook, [])
dict_players["Spitting Snook"] = Spitting_Snook

def effect_hound(step_given, itself, game):
    check_keywords(step_given, itself, game)
def Hound():
    return Player(ID.wildlife, "Hound", rare.substitute, 1, 1, 0, "Speed", effect_hound, [key.speed])
dict_players["Hound"] = Hound

def effect_hungry_vulture(step_given, itself, game):
    if step_given == step.injured_friend:
        target_deck = game.friendly_deck if friendly(game, itself) else game.opposing_deck
        target_deck.draw()
    check_keywords(step_given, itself, game)
def Hungry_Vulture():
    return Player(ID.wildlife, "Hungry Vulture", rare.substitute, 3, 1, 2, "When a friendly player is injured, draw a card", effect_hungry_vulture, [])
dict_players["Hungry Vulture"] = Hungry_Vulture

def effect_proud_lynx(step_given, itself, game):
    if step_given == step.entrance:
        max_cost_friendly = max([card.cost for card in game.friendly_field.cards if not card == itself])
        max_cost_opposing = max([card.cost for card in game.opposing_field.cards if not card == itself])
        if itself.cost > max(max_cost_friendly, max_cost_opposing):
            itself.give_stats(2, 1)
    check_keywords(step_given, itself, game)
def Proud_Lynx():
    return Player(ID.wildlife, "Proud Lynx", rare.substitute, 3, 2, 2, "Entrance: If it is the most expansive player on the field, gains +2;+1", effect_proud_lynx, [])
dict_players["Proud Lynx"] = Proud_Lynx

# TACTICS #################################################################################

def effect_howling(step_given, itself, game):
    target_field = game.friendly_field if friendly(game, itself) else game.opposing_field
    target_field.card.give_stats(1, 1)
def Howling():
    return Tactic(ID.wildlife, "Howling", rare.substitute, 1, "Give your players +1;+1", effect_howling, [])
dict_tactics["Howling"] = Howling

def effect_intimidation(step_given, itself, game):
    target_field = game.opposing_field if friendly(game, itself) else game.friendly_field
    cancel_status = game.no_cancel
    game.no_cancel = True
    target = until_target_in(game, [target_field], itself.owner, "Choose target {}".format(itself.name))
    game.no_cancel = cancel_status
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

def effect_final_charge(step_given, itself, game):
    target_field = game.friendly_field if friendly(game, itself) else game.opposing_field
    target_field.card.give_stats(3, 0)
    game.only_highest_attack = True
    game.two_goals_P1 = True
    game.two_goals_P2 = True
def Final_Charge():
    return Tactic(ID.wildlife, "Final Charge", rare.star, 7, "Give your player +3;0, only the highest attack scores this round, for 2 goals", effect_final_charge, [key.last_chance])
dict_tactics["Final Charge"] = Final_Charge

def effect_maternal_scream(step_given, itself, game):
    target_deck = game.friendly_deck if friendly(game, itself) else game.opposing_deck
    n_1_drop = len([card for card in target_deck.cards if (card.cost == 1 and card.__class__.__name__ == "Player")])
    n_card_drawn = 0
    while n_card_drawn < min(n_1_drop, 2):
        card = target_deck[0]
        if (card.cost == 1 and card.__class__.__name__ == "Player"):
            n_card_drawn += 1
            target_deck.draw()
        target_deck.shuffle()
def Maternal_Scream():
    return Tactic(ID.wildlife, "Maternal Scream", rare.starter, 2, "Draw 2 1-cost players", effect_maternal_scream, [])
dict_tactics["Maternal Scream"] = Maternal_Scream

def effect_ambush(step_given, itself, game):
    target_field = game.opposing_field if friendly(game, itself) else game.friendly_field
    for card in target_field.cards:
        if (card.position == pos.attack) and not (key.stuck_attack in card.all_keywords()):
            card.change_position(pos.defense)
def Ambush():
    return Tactic(ID.wildlife, "Ambush", rare.starter, 3, "Change all opposing players to defending position", effect_ambush, [key.last_chance])
dict_tactics["Ambush"] = Ambush

def effect_wild_hounds(step_given, itself, game):
    target_field = game.friendly_field if friendly(game, itself) else game.opposing_field
    player = game.friendly_player if friendly(game, itself) else game.opposing_player
    for n in range(target_field.size):
        summon(game, player, dict_players["Hound"](), position=pos.attack)
def Wild_Hounds():
    return Tactic(ID.wildlife, "Wild Hounds", rare.starter, 2, "Summon a 1;0 Hound (ATK) with Speed for each opposing player", effect_wild_hounds, [])
dict_tactics["Wild Hounds"] = Wild_Hounds

# GEARS ###################################################################################

def Metal_Claw():
    return Gear(ID.wildlife, "Metal Claw", rare.substitute, 2, 2, 0, "Last chance", [key.last_chance])
dict_gears["Metal Claw"] = Metal_Claw

def Sixth_Sense():
    return Gear(ID.wildlife, "Sixth Sense", rare.substitute, 1, 0, 1, "When you score a goal, draw a card", [key.draw_goal])
dict_gears["Sixth Sense"] = Sixth_Sense

############################################################################################
# HISTORICAL
############################################################################################

# PLAYERS ##################################################################################

def effect_greedy_pirate(step_given, itself, game):
    if step_given == step.entrance:
        target_deck = game.friendly_deck if friendly(game, itself) else game.opposing_deck
        target_deck.draw()
        target_hand = game.friendly_hand if friendly(game, itself) else game.opposing_hand
        target_hand.exile()
    check_keywords(step_given, itself, game)
def Greedy_Pirate():
    return Player(ID.historical, "Greedy Pirate", rare.substitute, 1, 1, 1, "Entrance: Draw a card, then exile a card", effect_greedy_pirate, [])
dict_players["Greedy Pirate"] = Greedy_Pirate

def effect_nepolaon(step_given, itself, game):
    player = game.friendly_player if friendly(game, itself) else game.opposing_player
    if step_given == step.entrance:
        for n in range(game.n_cards_played_this_turn - 1):
            summon(game, player, dict_players["Musketeer"](), position=pos.attack)
def Nepolaon():
    return Player(ID.historical, "Nepolaon", rare.star, 2, 1, 1, "Entrance: Summon a 1;1 Musketeer (ATK) for each other card you played this turn", effect_nepolaon, [])
dict_players["Nepolaon"] = Nepolaon

def effect_musketeer(step_given, itself, game):
    check_keywords(step_given, itself, game)
def Musketeer():
    return Player(ID.historical, "Musketeer", rare.substitute, 1, 1, 1, "", effect_musketeer, [])
dict_players["Musketeer"] = Musketeer

# TACTICS #################################################################################

# GEARS ###################################################################################

############################################################################################
# FANTASY
############################################################################################

# PLAYERS ##################################################################################

def effect_elise_ice_princess(step_given, itself, game):
    if step_given == step.entrance:
        target_field = game.friendly_field if friendly(game, itself) else game.opposing_field
        target_field.give_stats(0, 2, pos.defense)
    check_keywords(step_given, itself, game)
def Elise_Ice_Princess():
    return Player(ID.fantasy, "Elise, Ice Princess", rare.star, 6, 5, 5, "Entrance: Give 0/+2 to your players in defence position", effect_elise_ice_princess, [])
dict_players["Elise, Ice Princess"] = Elise_Ice_Princess

# TACTICS #################################################################################

# GEARS ###################################################################################

def Shining_Armor():
    return Gear(ID.fantasy, "Shining Armor", rare.substitute, 3, 1, 4, "", [])
dict_gears["Shining Armor"] = Shining_Armor

############################################################################################
# FUTURISTIC
############################################################################################

# PLAYERS ##################################################################################

def effect_acid_blob(step_given, itself, game):
    target_field = game.opposing_field if friendly(game, itself) else game.friendly_field
    if step_given == step.injury:
        if target_field.size > 0:
            injure_step(game, [target_field.cards[random.randint(0, target_field.size - 1)]])
    check_keywords(step_given, itself, game)
def Acid_Blob():
    return Player(ID.futuristic, "Acid Blob", rare.starter, 3, 1, 2, "Injury: Injure a random opposing player", effect_acid_blob, [])
dict_players["Acid Blob"] = Acid_Blob

# TACTICS #################################################################################

def effect_nuclear_bomb(step_given, itself, game):
    all_cards = np.append(game.opposing_field.cards, game.friendly_field.cards)
    injure_step(game, all_cards)
def Nuclear_Bomb():
    return Tactic(ID.futuristic, "Nuclear Bomb", rare.starter, 6, "Injure all players (bench included)", effect_nuclear_bomb, [])
dict_tactics["Nuke Explosion"] = Nuclear_Bomb

# GEARS ###################################################################################

############################################################################################
# MONSTRUOUS
############################################################################################

# PLAYERS ##################################################################################

def effect_two_sided_amalgam(step_given, itself, game):
    player = game.friendly_player if friendly(game, itself) else game.opposing_player
    if step_given == step.injury:
        summon(game, player, dict_players["Other Side"](), position=pos.defense)
    check_keywords(step_given, itself, game)
def Two_Sided_Amalgam():
    return Player(ID.monstruous, "Two-Sided Amalgam", rare.substitute, 2, 2, 0, "Injury: Summon a 0;2 Other Side (DEF)", effect_two_sided_amalgam, [])
dict_players["Two-Sided Amalgam"] = Two_Sided_Amalgam

def effect_other_side(step_given, itself, game):
    check_keywords(step_given, itself, game)
def Other_Side():
    return Player(ID.monstruous, "Other Side", rare.substitute, 2, 0, 2, "", effect_other_side, [])
dict_players["Other Side"] = Other_Side

# TACTICS #################################################################################

# GEARS ###################################################################################

def Dark_Volume():
    return Gear(ID.monstruous, "Dark Volume", rare.starter, 2, 1, 1, "Gain +1;+1 when you exile a card", [key.gain_pX_pX_exiled])
dict_gears["Dark Volume"] = Dark_Volume