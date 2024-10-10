import numpy as np
import random

class State:
    def __init__(self):
        self.base = "BASE"
        self.benching = "BENCHING"
        self.gear = "GEAR"
        self.combat = "COMBAT"
        self.playing = "PLAYING"
        self.forced_summon = "FORCED SUMMON"
        self.targeting = "TARGETING"

state = State()

class Rarity:
    def __init__(self):
        self.substitute = "SUBSTITUTE"
        self.starter = "STARTER"
        self.star = "STAR"

rare = Rarity()

class Keyword:
    def __init__(self):
        self.last_chance = "LAST CHANCE"
        self.distance = "DISTANCE"
        self.speed = "SPEED"
        self.no_injury_battle = "NO INJURY BATTLE"
        self.no_injury_out_battle = "NO INJURY OUT BATTLE"
        self.draw_end_turn = "DRAW END TURN"
        self.draw_stat_reduced = "DRAW STAT REDUCED"
        self.draw_stat_increased = "DRAW STAT INCREASED"
        self.draw_goal = "DRAW GOAL"
        self.summon_snake = "SUMMON SNAKE"
        self.give_m1_m1 = "GIVE M1 M1"
        self.give_p1_p1 = "GIVE P1 P1"
        self.other_stat_reduced = "OTHER STAT REDUCED"
        self.gain_0_p1_attacked = "GAIN 0 P1 ATTACKED"
        self.resurect = "RESURECT"
        self.gain_pX_pX_exiled = "GAIN PX PX EXILED"
        self.defender_attack = "DEFENDER ATTACK"
        self.reduce_gear_cost = "REDUCE GEAR COST"
        self.back_to_bench = "BACK TO BENCH"
        self.agile = "AGILE"
        self.stuck_attack = "STUCK ATTACK"
        self.stuck_defense = "STUCK DEFENSE"
        self.untargetable_combat = "UNTARGETABLE COMBAT"

key = Keyword()

class Position:
    def __init__(self):
        self.attack = "ATTACK"
        self.defense = "DEFENSE"
        self.none = "NONE"
        self.highlighted = "HIGHLIGHTED"

pos = Position()

class Identity:
    def __init__(self):
        self.wildlife = "WILDLIFE"
        self.historical = "HISTORICAL"
        self.fantasy = "FANTASY"
        self.futuristic = "FUTURISTIC"
        self.monstruous = "MONSTRUOUS"

ID = Identity()

def split_text(text, char_limit=16):
    words = text.split()
    lines = []
    current_line = "| "

    for word in words:
        if len(current_line) + len(word) + 1 <= char_limit:
            if current_line != "| ":
                current_line += " " + word
            else:
                current_line += word
        else:
            lines.append(current_line + "{} |".format((18 - len(current_line))*" "))
            current_line = "| " + word

    if current_line:
        lines.append(current_line + "{} |".format((18 - len(current_line))*" "))

    return '\n'.join(lines), len(lines)

def split_text_tk(text, char_limit=20):
    words = text.split()
    lines = []
    current_line = ""

    for word in words:
        if len(current_line) + len(word) + 1 <= char_limit:
            if current_line != "":
                current_line += " " + word
            else:
                current_line += word
        else:
            lines.append(current_line)
            current_line = word

    if current_line:
        lines.append(current_line)

    return '\n'.join(lines)

class Step:
    def __init__(self):
        self.entrance = "ENTRANCE"
        self.attack = "ATTACK"
        self.defense = "DEFENSE"
        self.injury = "INJURY"
        self.injured_friend = "INJURED FRIEND"
        self.end_round = "END ROUND"
        self.end_turn = "END TURN"
        self.draw = "DRAW"
        self.goal_scored = "GOAL SCORED"
        self.tactic_played = "TACTIC PLAYED"
        self.gear_played = "GEAR PLAYED"
        self.player_played = "PLAYER PLAYED"

step = Step()

def base_sentence(game):
    if game.friendly_thinking[0] >= min([card.cost for card in game.friendly_hand.cards]):
        game.info.instructions.set("Try to play a card")
    elif not np.all([(card.attack_button.state == "disabled" and card.defense_button.state == "disabled") for card in game.friendly_field.cards]):
        game.info.instructions.set("Don't forget to attack")
    else:
        game.info.instructions.set("This looks done")

def friendly(game, card):
    yes = card.owner == game.friendly_player
    return yes

def get_target(game):
    game.state = state.targeting
    game.root.wait_variable(game.indicator_target)
    if game.indicator_target.get() == 0:
        game.state = state.base
        return None
    else:
        chosen_target = game.target
        game.target = None
        game.indicator_target.set(0)
        game.state = state.base
        return chosen_target

def until_target_in(game, target_place_array, player, message = "Choose target", for_gear = False, for_combat = False):
    game.info.instructions.set(message)
    n_targets = 0
    for target_place in target_place_array:
        if for_combat:
            n_targets += len([card for card in target_place.cards if not (key.untargetable_combat in card.all_keywords())])
        elif for_gear:
            n_targets += len([card for card in target_place.cards if card.gear == None])
        else:
            n_targets += target_place.size
    if n_targets == 0:
        return None
    resolved = False
    while not resolved:
        if player == game.friendly_player:
            target = get_target(game)
        else:
            target_place_number = random.randint(0, len(target_place_array) - 1)
            target_place = target_place_array[target_place_number]
            target_number = random.randint(0, target_place.size - 1)
            target = target_place.cards[target_number]
        if target == None:
            return None
        if target.place in target_place_array:
            if ((not for_gear) or (for_gear and target.gear == None)) and ((not for_combat) or (for_combat and not key.untargetable_combat in target.all_keywords())):
                resolved = True
    game.info.instructions.set("Try to play a card")
    return target

def summon(game, player, card, position = pos.none):
    cancel_status = game.no_cancel
    game.no_cancel = True
    game.add_card_in_holder(card, player)
    card.play_effect(position)
    game.no_cancel = cancel_status
    return card

def injure(game, card):
    if card.place == game.friendly_field:
        game.friendly_field.remove_card(card.number)
        game.friendly_hospital.add_card(card)
    else:
        game.opposing_field.remove_card(card.number)
        game.opposing_hospital.add_card(card)

def injure_all(game, array_cards):
    for card in array_cards:
        injure(game, card)

def injure_step(game, array_cards):
    injure_all(game, array_cards)
    for card in array_cards:
        card.effect(step.injury, card, game)
        card.gear = None
    for card in game.opposing_field.cards:
        for n in range(len([card for card in array_cards if not friendly(game, card)])):
            card.effect(step.injured_friend, card, game)
        card.gear = None
    for card in game.friendly_field.cards:
        for n in range(len([card for card in array_cards if friendly(game, card)])):
            card.effect(step.injured_friend, card, game)

def check_keywords(step_given, card, game):
    field_side_card = game.friendly_field if friendly(game, card) else game.opposing_field
    field_against_card = game.opposing_field if friendly(game, card) else game.friendly_field
    deck_side_card = game.friendly_deck if friendly(game, card) else game.opposing_deck
    deck_against_card = game.opposing_deck if friendly(game, card) else game.friendly_deck
    hand_side_card = game.friendly_hand if friendly(game, card) else game.opposing_hand
    hand_against_card = game.opposing_hand if friendly(game, card) else game.friendly_hand
    if key.draw_end_turn in card.all_keywords() and step_given == step.end_round:
        deck_side_card.draw()
    if key.draw_goal in card.all_keywords() and step_given == step.goal_scored:
        deck_side_card.draw()