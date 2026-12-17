import numpy as np
import random
from tkinter import *
from tkinter import ttk

dict_ID_color = {"WILDLIFE": "peachpuff", "HISTORICAL": "lightsteelblue", "FANTASY": "lemonchiffon", "FUTURISTIC": "palegreen", "MONSTROUS": "silver"}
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

    # Stats on a card: black as printed, green if higher, red if lower
    for kind in ("Attack", "Defense"):
        for change, color, size in (("Same", "black", 8), ("Up", "#006400", 11), ("Down", "#B00000", 11)):
            name = f"{change}.{kind}.TButton"
            style.configure(name, foreground=color, font=("Arial", size, "bold"))
            style.map(name, foreground=[("disabled", color)])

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

typecard = Type()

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
        self.give_stat_when_injured = "GIVE STAT WHEN INJURED"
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
    text_widget.tag_configure("bold", font=("Helvetica", 10, "bold"))
    start = "1.0"
    while True:
        start = text_widget.search(word, start, stopindex=END)
        if not start:
            break
        end = f"{start}+{len(word)}c"
        text_widget.tag_add("bold", start, end)
        start = end

def apply_bold_to_all_words(text_widget):
    list_words = ["Entrance:", "Injury:", "Last chance", "Distance", "Speed", "Flying", "GEAR:", "Entrance", "Injury"]
    for word in list_words:
        apply_bold_to_word(word, text_widget)

def get_curr_screen_geometry():
    rootgeo = Tk()
    rootgeo.update_idletasks()
    rootgeo.attributes('-fullscreen', True)
    rootgeo.state('iconic')
    geometry = rootgeo.winfo_geometry()
    rootgeo.destroy()
    width, height, x_offset, y_offset = map(int, geometry.replace('x', '+').split('+'))
    return width, height, x_offset, y_offset

def initialize():
    root = Tk()
    root.columnconfigure(0, weight=1)
    root.rowconfigure(0, weight=1)
    root.title("GOAL: The Card Game")
    content = ttk.Frame(root)
    content.grid(column=0, row=0, sticky=(N, S, E, W))
    content.columnconfigure(0, weight=1)
    content.rowconfigure(0, weight=1)
    content.rowconfigure(1, weight=1)
    content.rowconfigure(2, weight=1)
    style = ttk.Style()
    configure_style(style)
    
    screen_width, screen_height, x_offset, y_offset = get_curr_screen_geometry()
    
    return root, content, screen_width, screen_height, x_offset, y_offset