import numpy as np
import random
from tkinter import *
from matplotlib.colors import to_rgb, to_hex

dict_ID_color = {"WILDLIFE": "peachpuff", "HISTORICAL": "lightsteelblue", "FANTASY": "lemonchiffon", "FUTURISTIC": "palegreen", "MONSTRUOUS": "silver"}
dict_pos_color = {"ATTACK": "red", "DEFENSE": "limegreen", "NONE": "grey", "HIGHLIGHTED": "gold", "COMBAT": "orange"}
dict_rare_color = {"SUBSTITUTE": "black", "STARTER": "darkviolet", "STAR": "chocolate"}
dict_type_color = {"TACTIC": "darkgreen", "GEAR": "darkblue", "PLAYER": "darkred"}

def configure_style(style):
    style.theme_use("alt")
    for ID in dict_ID_color:
        for rare in dict_rare_color:
            style.configure("Name."+ID+"."+rare+".TButton", background=dict_ID_color[ID], font=("Arial", 9, "bold"), foreground=dict_rare_color[rare])
            style.configure("Name."+ID+"."+rare+".TLabel", background=dict_ID_color[ID], font=("Arial", 9, "bold"), foreground=dict_rare_color[rare])
        style.configure("Player."+ID+".TLabel", background=dict_ID_color[ID], font=("Arial", 8, "bold"), anchor="center", foreground="darkred")
        style.configure("Tactic."+ID+".TLabel", background=dict_ID_color[ID], font=("Arial", 8, "bold"), anchor="center", foreground="darkgreen")
        style.configure("Gear."+ID+".TLabel", background=dict_ID_color[ID], font=("Arial", 8, "bold"), anchor="center", foreground="darkblue")
        style.configure("Descr."+ID+".TLabel", background=dict_ID_color[ID], anchor="center", font=("Arial", 9, "bold"))
        style.configure("Cost."+ID+".TLabel", background=dict_ID_color[ID], font=("Arial", 10), foreground="darkblue")
        style.configure("Inner"+ID+".TFrame", background=dict_ID_color[ID])
    style.configure("Attack.TButton", background="lightcoral", foreground="darkred", font=("Arial", 8, "bold"))
    style.configure("BigAttack.TButton", background="lightcoral", foreground="darkred", font=("Arial", 24, "bold"))
    style.map("Attack.TButton", background=[("disabled", "mistyrose")], foreground=[("disabled", "darkred")])
    style.configure("Defense.TButton", background="greenyellow", foreground="darkgreen", font=("Arial", 8, "bold"))
    style.configure("BigDefense.TButton", background="greenyellow", foreground="darkgreen", font=("Arial", 24, "bold"))
    style.map("Defense.TButton", background=[("disabled", "mintcream")], foreground=[("disabled", "darkgreen")])
    style.configure("Friendly.TFrame", background="honeydew")
    style.configure("Opposing.TFrame", background="mistyrose")
    style.configure("Friendly.TLabel", background="honeydew")
    style.configure("Opposing.TLabel", background="mistyrose")
    style.configure("Friendly.TButton", background="honeydew")
    style.configure("Opposing.TButton", background="mistyrose")
    style.configure("Deck.TFrame", background="darkslateblue")
    style.configure("Deck.TButton", background="darkslateblue", foreground="white")
    style.configure("Deck.TLabel", background="darkslateblue", foreground="white")
    style.configure("Exile.TFrame", background="skyblue")
    style.configure("Exile.TButton", background="skyblue")
    style.configure("Hand.TFrame", background="lavender")
    style.configure("General.TButton", background="khaki")
    style.configure("General.TLabel", background="khaki")
    style.configure("Thinking.TLabel", background="khaki", foreground="darkblue", font=("Arial", 12, "bold"))
    style.configure("Instructions.TLabel", background="khaki", font=("Arial", 10))
    style.configure("FriendlyScore.TLabel", background="khaki", foreground="darkgreen", font=("Arial", 12, "bold"))
    style.configure("OpposingScore.TLabel", background="khaki", foreground="darkred", font=("Arial", 12, "bold"))
    style.configure("End.TLabel", background="khaki", font=("Arial", 24, "bold"))
    style.configure("End.TButton", background="khaki", font=("Arial", 24, "bold"))

def interpolate_color_round_trip(color1, color2, step, total_steps):
    # Determine the midpoint
    midpoint = total_steps // 2
    # Convert hex colors to RGB tuples
    color1_rgb = to_rgb(color1)
    color2_rgb = to_rgb(color2)
    # Determine the interpolation factor based on the step
    if step <= midpoint:
        # Interpolate from color1 to color2 up to the midpoint
        factor = step / midpoint
    else:
        # Interpolate back from color2 to color1 after the midpoint
        factor = (total_steps - step) / midpoint
    # Calculate the interpolated RGB values
    interpolated_rgb = [
        color1_rgb[i] + (color2_rgb[i] - color1_rgb[i]) * factor
        for i in range(3)
    ]
    # Convert the interpolated RGB color back to hex
    return to_hex(interpolated_rgb)

class State:
    def __init__(self):
        self.base = "BASE"
        self.playing = "PLAYING"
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
        self.flying = "FLYING"
        self.draw_end_turn = "DRAW END TURN"
        self.draw_stat_reduced = "DRAW STAT REDUCED"
        self.draw_stat_increased = "DRAW STAT INCREASED"
        self.draw_goal = "DRAW GOAL"
        self.summon_snake = "SUMMON SNAKE"
        self.give_m1_m1 = "GIVE M1 M1"
        self.give_m1_m1_all = "GIVE M1 M1 ALL"
        self.give_p1_p1 = "GIVE P1 P1"
        self.other_stat_reduced = "OTHER STAT REDUCED"
        self.resurrect = "RESURRECT"
        self.gain_p1_p1_exiled = "GAIN P1 P1 EXILED"
        self.defender_attack = "DEFENDER ATTACK"
        self.reduce_gear_cost = "REDUCE GEAR COST"
        self.back_to_bench = "BACK TO BENCH"
        self.agile = "AGILE"
        self.stuck_attack = "STUCK ATTACK"
        self.stuck_defense = "STUCK DEFENSE"
        self.untargetable_combat = "UNTARGETABLE COMBAT"
        self.gain_0_p1_when_defends = "GAIN 0 P1 WHEN DEFENDS"
        self.change_pos_if_injured = "CHANGE POS IF INJURED"
        self.no_opposing_goals = "NO OPPOSING GOALS"
        self.no_leaving_bench = "NO LEAVING BENCH"
        self.summon_goblin = "SUMMON GOBLIN"
        self.set_max_stats = "SET MAX STATS"

key = Keyword()

class Position:
    def __init__(self):
        self.attack = "ATTACK"
        self.defense = "DEFENSE"
        self.none = "NONE"
        self.highlighted = "HIGHLIGHTED"
        self.over = "OVER"

pos = Position()

class Identity:
    def __init__(self):
        self.wildlife = "WILDLIFE"
        self.historical = "HISTORICAL"
        self.fantasy = "FANTASY"
        self.futuristic = "FUTURISTIC"
        self.monstrous = "MONSTROUS"

ID = Identity()

class Step:
    def __init__(self):
        self.entrance = "ENTRANCE"
        self.attack = "ATTACK"
        self.defense = "DEFENSE"
        self.injury = "INJURY"
        self.injured_friend = "INJURED FRIEND"
        self.injured_opponent = "INJURED OPPONENT"
        self.end_round = "END ROUND"
        self.end_turn = "END TURN"
        self.start_turn = "START TURN"
        self.draw = "DRAW"
        self.exile = "EXILE"
        self.goal_scored = "GOAL SCORED"
        self.tactic_played = "TACTIC PLAYED"
        self.gear_played = "GEAR PLAYED"
        self.player_played = "PLAYER PLAYED"
        self.lost_stat = "LOST STAT"
        self.gained_stat = "GAINED STAT"
        self.attacked = "ATTACKED"
        self.defended = "DEFENDED"

step = Step()

def get_curr_screen_geometry():
    rootgeo = Tk()
    rootgeo.update_idletasks()
    rootgeo.attributes('-fullscreen', True)
    rootgeo.state('iconic')
    geometry = rootgeo.winfo_geometry()
    rootgeo.destroy()
    width, height, x_offset, y_offset = map(int, geometry.replace('x', '+').split('+'))
    return width, height, x_offset, y_offset

def apply_bold_to_word(word, text_widget):
    # Define a tag for bold text
    text_widget.tag_configure("bold", font=("Helvetica", 10, "bold"))
    # Start searching from the beginning of the text
    start = "1.0"
    while True:
        # Search for the word in the text
        start = text_widget.search(word, start, stopindex=END)
        # If the word is not found, stop the loop
        if not start:
            break
        # Find the end position of the word
        end = f"{start}+{len(word)}c"
        # Apply the bold tag to the found word
        text_widget.tag_add("bold", start, end)
        # Move the search starting point after the found word to search for more occurrences
        start = end

def apply_bold_to_all_words(text_widget):
    list_words = ["Entrance:", "Injury:", "Last chance", "Distance", "Speed", "Flying", "GEAR:", "Entrance", "Injury"]
    for word in list_words:
        apply_bold_to_word(word, text_widget)

def base_sentence(game):
    min_cost = min([card.cost.get() for card in game.friendly_hand]) if len(game.friendly_hand) > 0 else 1000
    friendly_thinking = game.info.P1_thinking if game.friendly_player == "P1" else game.info.P2_thinking
    if game.last_chance:
        game.info.update_instructions("Choose a Last chance card (if you want to)")
    elif friendly_thinking[0] >= min_cost:
        game.info.update_instructions("Want to play a card ? Click on it !")
    elif not np.all([((card.position == pos.attack and card.tired == True) or (card.position == pos.defense and (card.tired == True or key.defender_attack not in card.all_keywords()))) for card in game.friendly_field]) and len(game.opposing_field) > 0:
        game.info.update_instructions("Don't forget to attack !")
    else:
        game.info.update_instructions("Not much left to do...")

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

def until_target_in(game, target_place_array, player, message = "Choose target", for_gear = False, for_combat = False, button_message = None):
    game.info.update_instructions(message)
    if not button_message == None:
        game.info.general_info_button.configure(text=button_message)
    elif game.no_cancel:
        game.info.general_info_button.configure(text="Cannot cancel")
    else:
        game.info.general_info_button.configure(text="Cancel")
    n_targets = 0
    for target_place in target_place_array:
        if for_combat:
            n_targets += len([card for card in target_place if not (key.untargetable_combat in card.all_keywords())])
        elif for_gear:
            n_targets += len([card for card in target_place if card.gear == None])
        else:
            n_targets += len(target_place)
    if n_targets == 0:
        return None
    resolved = False
    while not resolved:
        if player == game.friendly_player and not game.force_random:
            target = get_target(game)
        else:
            target_place_number = random.randint(0, len(target_place_array) - 1)
            target_place = target_place_array[target_place_number]
            target_number = random.randint(0, len(target_place) - 1)
            target = target_place[target_number]
        if target == None:
            game.info.update_instructions("Try to play a card")
            return None
        if target.place in target_place_array:
            if ((not for_gear) or (for_gear and target.gear == None)) and ((not for_combat) or (for_combat and not key.untargetable_combat in target.all_keywords())):
                resolved = True
    game.info.update_instructions("Try to play a card")
    return target

def summon(game, player, card, position = pos.none):
    cancel_status = game.no_cancel
    game.no_cancel = True
    game.add_card_in_holder(card, player)
    card.play_effect(position)
    game.no_cancel = cancel_status
    return card

def injure(game, card):
    target_hospital = game.friendly_hospital if friendly(game, card) else game.opposing_hospital
    card.move_to(target_hospital)

def injure_all(game, array_cards):
    for card in array_cards:
        reset_card(card)
        injure(game, card)

def injure_step(game, array_cards):
    injure_all(game, array_cards)
    for card in array_cards:
        card.effect(step.injury, card, game)
        card.remove_gear(change_stats=False)
        card.keywords = card.init_keywords
        print(card.init_keywords)
        print(card.keywords)
    for card_opp in game.opposing_field:
        for n in range(len([card for card in array_cards if not friendly(game, card)])):
            card_opp.effect(step.injured_friend, card_opp, game)
        for n in range(len([card for card in array_cards if friendly(game, card)])):
            card_opp.effect(step.injured_opponent, card_opp, game)
    for card_friend in game.friendly_field:
        for n in range(len([card for card in array_cards if friendly(game, card)])):
            card_friend.effect(step.injured_friend, card_friend, game)
        for n in range(len([card for card in array_cards if not friendly(game, card)])):
            card_friend.effect(step.injured_opponent, card_friend, game)

def reset_card(card):
    card.tired = True
    card.position = pos.none
    card.attack.set(card.init_attack)
    card.defense.set(card.init_defense)
    card.cost.set(card.init_cost)
    # card.attack_button.state(["disabled"])
    # card.defense_button.state(["disabled"])