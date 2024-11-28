import numpy as np
import random
from tkinter import *
from tkinter import ttk

dict_ID_color = {"WILDLIFE": "peachpuff", "HISTORICAL": "lightsteelblue", "FANTASY": "lemonchiffon", "FUTURISTIC": "palegreen", "MONSTRUOUS": "silver"}
dict_pos_color = {"ATTACK": "red", "DEFENSE": "limegreen", "NONE": "grey", "HIGHLIGHTED": "gold", "COMBAT": "orange"}
dict_rare_color = {"SUBSTITUTE": "black", "STARTER": "darkviolet", "STAR": "chocolate"}
dict_type_color = {"TACTIC": "darkgreen", "GEAR": "darkblue", "PLAYER": "darkred"}

def configure_style(style):
    style.configure("Attack.TButton", background="lightcoral", foreground="darkred", font=("Arial", 8, "bold"))
    style.configure("BigAttack.TButton", background="lightcoral", foreground="darkred", font=("Arial", 24, "bold"))
    style.map("Attack.TButton", background=[("disabled", "mistyrose")], foreground=[("disabled", "darkred")])
    style.configure("Defense.TButton", background="greenyellow", foreground="darkgreen", font=("Arial", 8, "bold"))
    style.configure("BigDefense.TButton", background="greenyellow", foreground="darkgreen", font=("Arial", 24, "bold"))
    style.map("Defense.TButton", background=[("disabled", "mintcream")], foreground=[("disabled", "darkgreen")])

class State:
    def __init__(self):
        self.base = "BASE"
        self.playing = "PLAYING"
        self.targeting = "TARGETING"

state = State()

class Type:
    def __init__(self):
        self.player = "PLAYER"
        self.tactic = "TACTIC"
        self.gear = "GEAR"

type = Type()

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