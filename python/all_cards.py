from defs import Player, Tactic, Gear, rare, pos, ID, key
import numpy as np
from card_tools import *
import random

############################################################################################
# WILDLIFE
############################################################################################

# PLAYERS ##################################################################################

def effect_cool_ant(step_given, itself, game):
    player = game.friendly_player if friendly(game, itself) else game.opposing_player
    if step_given == step.entrance:
        summon(game, player, Ant(), position=pos.attack)
    check_keywords(step_given, itself, game)
def Cool_Ant():
    return Player(ID.wildlife, "Cool Ant", rare.substitute, 1, 1, 0, "Entrance: Summon a 1;0 Ant (ATK)", effect_cool_ant, [])

def effect_ant(step_given, itself, game):
    check_keywords(step_given, itself, game)
def Ant():
    return Player(ID.wildlife, "Ant", rare.substitute, 1, 1, 0, "", effect_ant, [])

def effect_wild_boar(step_given, itself, game):
    if step_given == step.end_round:
        itself.give_stats(1, 0)
    check_keywords(step_given, itself, game)
def Wild_Boar():
    return Player(ID.wildlife, "Wild Boar", rare.substitute, 2, 2, 1, "Gains +1/0 at the end of each round", effect_wild_boar, [])

def effect_starving_heya(step_given, itself, game):
    player = game.friendly_player if friendly(game, itself) else game.opposing_player
    n_place_in_hand = 7 - game.friendly_hand.size if friendly(game, itself) else 7 - game.opposing_hand.size
    if step_given == step.entrance:
        for n in range(n_place_in_hand):
            summon(game, player, Hyena(), position=pos.attack)
    check_keywords(step_given, itself, game)
def Starving_Heya():
    return Player(ID.wildlife, "Starving Heya", rare.star, 6, 2, 2, "Entrance: Summon a 2;0 Hyena (ATK) for each empty place in hand", effect_starving_heya, [])

def effect_hyena(step_given, itself, game):
    check_keywords(step_given, itself, game)
def Hyena():
    return Player(ID.wildlife, "Hyena", rare.substitute, 2, 2, 0, "", effect_hyena, [])

def effect_pack_hyena(step_given, itself, game):
    if step_given == step.entrance:
        n_attackers = len([card for card in game.friendly_field.cards if card.position == pos.attack]) if friendly(game, itself) else len([card for card in game.opposing_field.cards if card.position == pos.attack])
        itself.attack += n_attackers
    check_keywords(step_given, itself, game)
def Pack_Hyena():
    return Player(ID.wildlife, "Pack Hyena", rare.starter, 4, 3, 3, "Entrance: Gain +1/+0 for each of your attacking players", effect_pack_hyena, [])

def effect_fast_rabbit(step_given, itself, game):
    check_keywords(step_given, itself, game)
def Fast_Rabbit():
    return Player(ID.wildlife, "Fast Rabbit", rare.substitute, 1, 1, 1, "Speed", effect_fast_rabbit, [key.speed])

def effect_queen_bee(step_given, itself, game):
    if step_given == step.entrance:
        (target_deck, target_bench) = (game.friendly_deck, game.friendly_bench) if itself.owner == game.friendly_player else (game.opposing_deck, game.opposing_bench)
        for i in range(target_bench.size):
            target_deck.draw()
    check_keywords(step_given, itself, game)
def Queen_Bee():
    return Player(ID.wildlife, "Queen Bee", rare.starter, 2, 2, 1, "Entrance: Draw a card for each player on your bench", effect_queen_bee, [])

def effect_raging_badger(step_given, itself, game):
    check_keywords(step_given, itself, game)
def Raging_Badger():
    return Player(ID.wildlife, "Raging Badger", rare.substitute, 3, 5, 0, "Last chance", effect_raging_badger, [key.stuck_attack])

def effect_angry_rhino(step_given, itself, game):
    check_keywords(step_given, itself, game)
def Angry_Rhino():
    return Player(ID.wildlife, "Angry Rhino", rare.substitute, 4, 4, 3, "Last chance, Speed", effect_angry_rhino, [key.last_chance, key.speed])

def fish_out_of_water(step_given, itself, game):
    check_keywords(step_given, itself, game)
def Fish_Out_Of_Water():
    return Player(ID.wildlife, "Fish Out Of Water", rare.substitute, 0, 1, 0, "", fish_out_of_water, [])

def effect_quiet_cameleon(step_given, itself, game):
    check_keywords(step_given, itself, game)
def Quiet_Cameleon():
    return Player(ID.wildlife, "Quiet Cameleon", rare.substitute, 2, 2, 1, "Cannot be targeted as combat opponent", effect_quiet_cameleon, [key.untargetable_combat])

def effect_spitting_snook(step_given, itself, game):
    target_field = game.opposing_field if friendly(game, itself) else game.friendly_field
    if step_given == step.goal_scored:
        if target_field.size > 0:
            injure_step(game, [target_field.cards[random.randint(0, target_field.size - 1)]])
    check_keywords(step_given, itself, game)
def Spitting_Snook():
    return Player(ID.wildlife, "Spitting Snook", rare.star, 5, 5, 5, "When you score a goal, injure a random opposing player", effect_spitting_snook, [])

def effect_hound(step_given, itself, game):
    check_keywords(step_given, itself, game)
def Hound():
    return Player(ID.wildlife, "Hound", rare.substitute, 1, 1, 0, "Speed", effect_hound, [key.speed])

def effect_hungry_vulture(step_given, itself, game):
    if step_given == step.injured_friend:
        target_deck = game.friendly_deck if friendly(game, itself) else game.opposing_deck
        target_deck.draw()
    check_keywords(step_given, itself, game)
def Hungry_Vulture():
    return Player(ID.wildlife, "Hungry Vulture", rare.substitute, 3, 1, 2, "When a friendly player is injured, draw a card", effect_hungry_vulture, [])

def effect_proud_lynx(step_given, itself, game):
    if step_given == step.entrance:
        max_cost_friendly = max([card.cost for card in game.friendly_field.cards if not card == itself])
        max_cost_opposing = max([card.cost for card in game.opposing_field.cards if not card == itself])
        if itself.cost > max(max_cost_friendly, max_cost_opposing):
            itself.give_stats(2, 1)
    check_keywords(step_given, itself, game)
def Proud_Lynx():
    return Player(ID.wildlife, "Proud Lynx", rare.substitute, 3, 2, 2, "Entrance: If it is the most expansive player on the field, gains +2;+1", effect_proud_lynx, [])

# TACTICS #################################################################################

def effect_howling(step_given, itself, game):
    target_field = game.friendly_field if friendly(game, itself) else game.opposing_field
    target_field.card.give_stats(1, 1)
def Howling():
    return Tactic(ID.wildlife, "Howling", rare.substitute, 1, "Give your players +1;+1", effect_howling, [])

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

def effect_fox_brilliance(step_given, itself, game):
    if itself.owner == "P1":
        game.two_goals_P1 = True
    else:
        game.two_goals_P2 = True
def Fox_Brilliance():
    return Tactic(ID.wildlife, "Fox Brilliance", rare.starter, 3, "If you score this round, score 2 goals", effect_fox_brilliance, [])

def effect_final_charge(step_given, itself, game):
    target_field = game.friendly_field if friendly(game, itself) else game.opposing_field
    target_field.card.give_stats(3, 0)
    game.only_highest_attack = True
    game.two_goals_P1 = True
    game.two_goals_P2 = True
def Final_Charge():
    return Tactic(ID.wildlife, "Final Charge", rare.star, 7, "Give your player +3;0, only the highest attack scores this round, for 2 goals", effect_final_charge, [key.last_chance])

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

def effect_ambush(step_given, itself, game):
    target_field = game.opposing_field if friendly(game, itself) else game.friendly_field
    for card in target_field.cards:
        if (card.position == pos.attack) and not (key.stuck_attack in card.all_keywords()):
            card.change_position(pos.defense)
def Ambush():
    return Tactic(ID.wildlife, "Ambush", rare.starter, 3, "Change all opposing players to defending position", effect_ambush, [key.last_chance])

def effect_wild_hounds(step_given, itself, game):
    target_field = game.friendly_field if friendly(game, itself) else game.opposing_field
    player = game.friendly_player if friendly(game, itself) else game.opposing_player
    for n in range(target_field.size):
        summon(game, player, Hound(), position=pos.attack)
def Wild_Hounds():
    return Tactic(ID.wildlife, "Wild Hounds", rare.starter, 2, "Summon a 1;0 Hound (ATK) with Speed for each opposing player", effect_wild_hounds, [])

# GEARS ###################################################################################

def Metal_Claw():
    return Gear(ID.wildlife, "Metal Claw", rare.substitute, 2, 2, 0, "Last chance", [key.last_chance])

def Sixth_Sense():
    return Gear(ID.wildlife, "Sixth Sense", rare.substitute, 1, 0, 1, "When you score a goal, draw a card", [key.draw_goal])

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

def effect_yoga_ninja(step_given, itself, game):
    if step_given == step.entrance:
        target_field = game.opposing_field if friendly(game, itself) else game.friendly_field
        if (target_field.size > 0):
            cancel_status = game.no_cancel
            game.no_cancel = True
            target = until_target_in(game, [target_field], itself.owner, "Choose target {}".format(itself.name))
            game.no_cancel = cancel_status
            if not (target == None or key.stuck_attack in target.all_keywords() or key.stuck_defense in target.all_keywords()):
                if target.position == pos.attack:
                    target.change_position(pos.defense)
                elif target.position == pos.defense:
                    target.change_position(pos.attack)
    check_keywords(step_given, itself, game)
def Yoga_Ninja():
    return Player(ID.historical, "Yoga Ninja", rare.substitute, 2, 2, 2, "Entrance: Change target player's position", effect_yoga_ninja, [])

def effect_undecided_caveman(step_given, itself, game):
    if step_given == step.end_turn:
        if itself.position == pos.attack:
            itself.change_position(pos.defense)
        elif itself.position == pos.defense:
            itself.change_position(pos.attack)
    check_keywords(step_given, itself, game)
def Undecided_Caveman():
    return Player(ID.historical, "Undecided Caveman", rare.substitute, 3, 3, 3, "Changes position at the end of each turn, cannot change position otherwise", effect_undecided_caveman, [key.stuck_attack, key.stuck_defense])

def effect_nepolaon(step_given, itself, game):
    player = game.friendly_player if friendly(game, itself) else game.opposing_player
    if step_given == step.entrance:
        for n in range(game.n_cards_played_this_turn - 1):
            summon(game, player, Musketeer(), position=pos.attack)
def Nepolaon():
    return Player(ID.historical, "Nepolaon", rare.star, 2, 1, 1, "Entrance: Summon a 1;1 Musketeer (ATK) for each other card you played this turn", effect_nepolaon, [])

def effect_musketeer(step_given, itself, game):
    check_keywords(step_given, itself, game)
def Musketeer():
    return Player(ID.historical, "Musketeer", rare.substitute, 1, 1, 1, "", effect_musketeer, [])

def effect_zealous_monk(step_given, itself, game):
    if step_given == step.injury:
        target_deck = game.friendly_deck if friendly(game, itself) else game.opposing_deck
        target_deck.draw()
    check_keywords(step_given, itself, game)
def Zealous_Monk():
    return Player(ID.historical, "Zealous Monk", rare.substitute, 2, 1, 2, "Injury: Draw a card", effect_zealous_monk, [])

def effect_philosopher(step_given, itself, game):
    if step_given == step.tactic_played:
        target_deck = game.friendly_deck if friendly(game, itself) else game.opposing_deck
        target_deck.draw()
    check_keywords(step_given, itself, game)
def Philosopher():
    return Player(ID.historical, "Philosopher", rare.substitute, 3, 2, 2, "When you play a tactic from hand, draw a card", effect_philosopher, [])

def effect_old_archer(step_given, itself, game):
    check_keywords(step_given, itself, game)
def Old_Archer():
    return Player(ID.historical, "Old Archer", rare.substitute, 1, 1, 0, "Distance", effect_old_archer, [key.distance])

def effect_stinking_neanderthal(step_given, itself, game):
    if step_given == step.entrance:
        target_field = game.opposing_field if friendly(game, itself) else game.friendly_field
        target_bench = game.opposing_bench if friendly(game, itself) else game.friendly_bench
        if target_field.size > 0:
            cancel_status = game.no_cancel
            game.no_cancel = True
            target = until_target_in(game, [target_field], itself.owner, "Choose target {}".format(itself.name))
            game.no_cancel = cancel_status
            if not target == None:
                target.move_to(target_bench)
    check_keywords(step_given, itself, game)
def Stinking_Neanderthal():
    return Player(ID.historical, "Stinking Neanderthal", rare.substitute, 1, 0, 1, "Entrance: Send an opposing player to the bench", effect_stinking_neanderthal, [])

def effect_fire_juggler(step_given, itself, game):
    if step_given == step.draw:
        target_field = game.opposing_field if friendly(game, itself) else game.friendly_field
        if target_field.size > 0:
            n_target = random.randint(0, target_field.size - 1)
            target = target_field.cards[n_target]
            target.give_stats(-1, -1)
            if target.should_die():
                injure_step(game, [target])
    check_keywords(step_given, itself, game)
def Fire_Juggler():
    return Player(ID.historical, "Fire Juggler", rare.starter, 2, 1, 2, "When you draw a card, give -1;-1 to a random opposing player", effect_fire_juggler, [])

def effect_naked_mongol(step_given, itself, game):
    if step_given == step.end_round:
        injure_step(game, [itself])
    check_keywords(step_given, itself, game)
def Naked_Mongol():
    return Player(ID.historical, "Naked Mongol", rare.substitute, 1, 2, 0, "Speed, Destroy Naked Mongol at the end of this round ", effect_naked_mongol, [key.speed])

def effect_snake(step_given, itself, game):
    check_keywords(step_given, itself, game)
def Snake():
    return Player(ID.historical, "Snake", rare.substitute, 1, 1, 1, "", effect_snake, [])

def effect_last_emperor(step_given, itself, game):
    if step_given == step.entrance:
        self_score = game.info.P1_score if itself.owner == "P1" else game.info.P2_score
        other_score = game.info.P2_score if itself.owner == "P1" else game.info.P1_score
        if self_score < other_score:
            target_deck = game.friendly_deck if friendly(game, itself) else game.opposing_deck
            target_deck.draw()
            target_field = game.friendly_field if friendly(game, itself) else game.opposing_field
            for card in target_field.cards:
                card.tired = False
                if card.position == pos.attack:
                    card.attack_button.state(["!disabled"])
                elif card.position == pos.defense:
                    card.defense_button.state(["!disabled"])
                bonus = game.bonus_thinking_P1 if itself.owner == "P1" else game.bonus_thinking_P2
                itself.game.info.change_thinking_to(itself.owner, game.info.turn + bonus)
    check_keywords(step_given, itself, game)
def Last_Emperor():
    return Player(ID.historical, "Last Emperor", rare.star, 10, 5, 5, "Entrance: If you are losing, start a new turn", effect_last_emperor, [])

def effect_boarding_corsair(step_given, itself, game):
    check_keywords(step_given, itself, game)
def Boarding_Corsair():
    return Player(ID.historical, "Boarding Corsair", rare.substitute, 2, 1, 1, "Speed, Flying", effect_boarding_corsair, [key.speed, key.flying])            
                
# TACTICS #################################################################################

def effect_bad_reveal(step_given, itself, game):
    for card in game.opposing_field.cards:
        if ((card.position == pos.attack) and (not (key.stuck_attack in card.all_keywords())) and card.attack > card.defense):
            card.change_position(pos.defense)
        if ((card.position == pos.defense) and (not (key.stuck_defense in card.all_keywords())) and card.defense > card.attack):
            card.change_position(pos.attack)
    for card in game.friendly_field.cards:
        if ((card.position == pos.attack) and (not (key.stuck_attack in card.all_keywords())) and card.attack > card.defense):
            card.change_position(pos.defense)
        if ((card.position == pos.defense) and (not (key.stuck_defense in card.all_keywords())) and card.defense > card.attack):
            card.change_position(pos.attack)
def Bad_Reveal():
    return Tactic(ID.historical, "Bad Reveal", rare.starter, 3, "Change all players to their worst position (no change if ATK = DEF)", effect_bad_reveal, [])

def effect_hidden_treasure(step_given, itself, game):
    target_deck = game.friendly_deck if friendly(game, itself) else game.opposing_deck
    target_deck.draw()
    target_deck.draw()
def Hidden_Treasure():
    return Tactic(ID.historical, "Hidden Treasure", rare.substitute, 3, "Draw 2 cards", effect_hidden_treasure, [])

def effect_escape_smoke(step_given, itself, game):
    if game.friendly_field.size > 0:
        staying = game.friendly_field.cards[random.randint(0, game.friendly_field.size - 1)]
        for card in game.friendly_field.cards:
            if card != staying:
                card.move_to(game.friendly_bench)
    if game.opposing_field.size > 0:
        staying = game.opposing_field.cards[random.randint(0, game.opposing_field.size - 1)]
        for card in game.opposing_field.cards:
            if card != staying:
                card.move_to(game.opposing_bench)
def Escape_Smoke():
    return Tactic(ID.historical, "Escape Smoke", rare.star, 3, "Move all players to the bench except one for each team", effect_escape_smoke, [])

def effect_leech_treatment(step_given, itself, game):
    target_field = game.friendly_field if friendly(game, itself) else game.opposing_field
    target_deck = game.friendly_deck if friendly(game, itself) else game.opposing_deck
    cancel_status = game.no_cancel
    game.no_cancel = True
    target = until_target_in(game, [target_field], itself.owner, "Choose target {}".format(itself.name))
    game.no_cancel = cancel_status
    if target != None:
        target.give_stats(0, -1)
        if target.should_die():
            injure_step(game, [target])
        target_deck.draw()
def Leech_Treatment():
    return Tactic(ID.historical, "Leech Treatment", rare.substitute, 1, "Give 0;-1 to a friendly player, then draw a card", effect_leech_treatment, [])

def effect_backstabbing(step_given, itself, game):
    cancel_status = game.no_cancel
    game.no_cancel = True
    target = until_target_in(game, [game.friendly_field, game.opposing_field], itself.owner, "Choose target {}".format(itself.name))
    game.no_cancel = cancel_status
    if target != None:
        if target.position == pos.attack:
            target.give_stats(-pos.defense, 0)
        elif target.position == pos.defense:
            target.give_stats(0, -pos.attack)
        if target.should_die():
            injure_step(game, [target])
def Backstabbing():
    return Tactic(ID.historical, "Backstabbing", rare.starter, 2, "Last chance, Inflict damage to the position stat of a player equal to its other stat", effect_backstabbing, [key.last_chance])

def effect_stance_change(step_given, itself, game):
    target_field = game.friendly_field if friendly(game, itself) else game.opposing_field
    if target_field.size > 0:
        cancel_status = game.no_cancel
        game.no_cancel = True
        target = until_target_in(game, [target_field], itself.owner, "Choose target {}".format(itself.name))
        game.no_cancel = cancel_status
        if target != None:
            if (target.position == pos.attack) and (not (key.stuck_attack in target.all_keywords())):
                target.change_position(pos.defense)
            elif (target.position == pos.defense) and (not (key.stuck_defense in target.all_keywords())):
                target.change_position(pos.attack)
def Stance_Change():
    return Tactic(ID.historical, "Stance Change", rare.starter, 1, "Change a friendly player's position", effect_stance_change, [])

# GEARS ###################################################################################

def Old_Compass():
    return Gear(ID.historical, "Old Compass", rare.starter, 2, 0, 1, "Draw a card at the end of your turn", [key.draw_end_turn])

def Farmer_Rake():
    return Gear(ID.historical, "Farmer Rake", rare.substitute, 4, 2, 2, "Draw a card each time this player has its stats reduced", [key.draw_stat_reduced])

def Pharaoh_Sceptre():
    return Gear(ID.historical, "Pharaoh Sceptre", rare.star, 6, 3, 3, "At the end of your turn, draw a card, summon a 1;1 Snake (ATK), deal -1;-1 to a random opposing player, give +1;+1 to another random friendly player", [key.summon_snake, key.draw_end_turn, key.give_m1_m1, key.give_p1_p1])

def Wooden_Bow():
    return Gear(ID.historical, "Wooden Bow", rare.substitute, 2, 1, 0, "Distance", [key.distance])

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

# TACTICS #################################################################################

# GEARS ###################################################################################

def Shining_Armor():
    return Gear(ID.fantasy, "Shining Armor", rare.substitute, 3, 1, 4, "", [])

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

# TACTICS #################################################################################

def effect_nuclear_bomb(step_given, itself, game):
    all_cards = np.append(game.opposing_field.cards, game.friendly_field.cards)
    injure_step(game, all_cards)
def Nuclear_Bomb():
    return Tactic(ID.futuristic, "Nuclear Bomb", rare.starter, 6, "Injure all players (bench included)", effect_nuclear_bomb, [])

# GEARS ###################################################################################

############################################################################################
# MONSTRUOUS
############################################################################################

# PLAYERS ##################################################################################

def effect_two_sided_amalgam(step_given, itself, game):
    player = game.friendly_player if friendly(game, itself) else game.opposing_player
    if step_given == step.injury:
        summon(game, player, Other_Side(), position=pos.defense)
    check_keywords(step_given, itself, game)
def Two_Sided_Amalgam():
    return Player(ID.monstruous, "Two-Sided Amalgam", rare.substitute, 2, 2, 0, "Injury: Summon a 0;2 Other Side (DEF)", effect_two_sided_amalgam, [])

def effect_other_side(step_given, itself, game):
    check_keywords(step_given, itself, game)
def Other_Side():
    return Player(ID.monstruous, "Other Side", rare.substitute, 2, 0, 2, "", effect_other_side, [])

# TACTICS #################################################################################

# GEARS ###################################################################################

def Dark_Volume():
    return Gear(ID.monstruous, "Dark Volume", rare.starter, 2, 1, 1, "Gain +1;+1 when you exile a card", [key.gain_pX_pX_exiled])

############################################################################################

def check_keywords(step_given, card, game):
    field_side_card = game.friendly_field if friendly(game, card) else game.opposing_field
    field_against_card = game.opposing_field if friendly(game, card) else game.friendly_field
    deck_side_card = game.friendly_deck if friendly(game, card) else game.opposing_deck
    deck_against_card = game.opposing_deck if friendly(game, card) else game.friendly_deck
    hand_side_card = game.friendly_hand if friendly(game, card) else game.opposing_hand
    hand_against_card = game.opposing_hand if friendly(game, card) else game.friendly_hand
    if key.draw_end_turn in card.all_keywords() and step_given == step.end_turn:
        deck_side_card.draw()
    if key.draw_goal in card.all_keywords() and step_given == step.goal_scored:
        deck_side_card.draw()
    if key.draw_stat_reduced in card.all_keywords() and step_given == step.lost_stat:
        deck_side_card.draw()
    if key.summon_snake in card.all_keywords() and step_given == step.end_turn:
        summon(game, card.owner, Snake())
    if key.give_m1_m1 in card.all_keywords() and step_given == step.end_turn:
        if field_side_card.size > 0:
            target = field_against_card[random.randint(0, field_against_card.size - 1)]
            target.give_stats(-1, -1)
            if target.should_die():
                injure_step(game, [target])
    if key.give_p1_p1 in card.all_keywords() and step_given == step.end_turn:
        if field_side_card.size > 0:
            target = field_side_card[random.randint(0, field_side_card.size - 1)]
            target.give_stats(1, 1)
