import numpy as np
import random
from tkinter import *
from tkinter import ttk
from tkinter.font import Font

LAST_ROUND = 10  # extra rounds are played after it as long as the score is tied
MIN_FONT_PIXELS = 10  # letters lose parts below this size
scaled_fonts = {}  # (size, weight) -> Font whose size follows the size of the board
pixels_per_size = None  # current scale of these fonts, None as long as the board has its normal size

def scaled_size(size):
    if pixels_per_size is None:
        return size
    return -max(round(size * pixels_per_size), MIN_FONT_PIXELS)  # negative: in pixels

def scaled_font(size, weight="normal"):
    """Font for anything that has to grow and shrink with the board. Sizes are in points at the normal scale."""
    if (size, weight) not in scaled_fonts:
        # The board may have been resized before the first text with this font
        scaled_fonts[size, weight] = Font(family="Arial", size=scaled_size(size), weight=weight)
    return scaled_fonts[size, weight]

def scale_fonts(root, scale):
    """Change the size of the scaled fonts: every widget using them follows by itself."""
    global pixels_per_size
    pixels_per_size = root.winfo_fpixels("1i") / 72 * scale
    for (size, _), font in scaled_fonts.items():
        new_size = scaled_size(size)
        if font["size"] != new_size:
            font.configure(size=new_size)

def reset_fonts():
    """Forget the fonts of the previous game: they died with its window."""
    global pixels_per_size
    pixels_per_size = None
    scaled_fonts.clear()

RESIZE_MS = 40  # at most one new layout per RESIZE_MS while a window is being resized

def when_resized(widget, callback):
    """Call callback(width, height) when the size of a widget changes, but not for every pixel."""
    last_size = None
    pending = False

    def on_configure(event):
        nonlocal pending
        if event.widget == widget and not pending:
            pending = True
            widget.after(RESIZE_MS, apply)

    def apply():
        nonlocal last_size, pending
        pending = False
        size = widget.winfo_width(), widget.winfo_height()
        if size != last_size and min(size) > 1:
            last_size = size
            callback(*size)

    widget.bind("<Configure>", on_configure, add="+")
    widget.after(RESIZE_MS, apply)  # in case it got its size before this call

# Colors of the board, a football pitch
PITCH = "#1E4D36"
OWN, OPPOSING = "#2A6146", "#4A3A38"  # sides of the two teams
HAND, DECK, EXILE, INFOS = "#173B2A", "#2B3F6B", "#2F5468", "#E9DFB8"
LINE, FAINT_LINE = "#F4F8F5", "#5E8E74"  # white lines, places of the missing players
CLICK, CLICK_HOVER, DISABLED = "#F2C94C", "#FFE08A", "#B9C4BE"  # buttons
DANGER, DANGER_HOVER = "#D8432F", "#F08A78"  # buttons that lose something
ERROR, SUCCESS = "#FFA99B", "#9BE3A6"  # messages on a dark background

dict_ID_color = {"WILDLIFE": "#F6E7D6", "HISTORICAL": "#E1E8F2", "FANTASY": "#FBF3D5", "FUTURISTIC": "#DDF3EC", "MONSTROUS": "#E7E1EC"}
dict_ID_dark = {"WILDLIFE": "#A4582A", "HISTORICAL": "#3B5B8C", "FANTASY": "#8A640C", "FUTURISTIC": "#14796B", "MONSTROUS": "#58406E"}
STAT_COLOR = {"Attack": ("#F3C9C1", "#F08A78"), "Defense": ("#C9E7CC", "#7FD08A")}  # (pale, bright)
dict_pos_color = {"ATTACK": "#D8432F", "DEFENSE": "#3FA652", "NONE": "#20382D", "HIGHLIGHTED": "gold", "COMBAT": "orange"}
dict_rare_color = {"SUBSTITUTE": "white", "STARTER": "#EBDCFF", "STAR": "#FFD84A"}  # on the dark colors
dict_type_color = {"TACTIC": "darkgreen", "GEAR": "darkblue", "PLAYER": "darkred"}

def apply_theme(root):
    """Default look of every widget of a window and of those it opens, unless they choose another."""
    root.configure(background=PITCH)
    for option, value in {"Toplevel.background": PITCH, "Frame.background": PITCH, "Canvas.background": PITCH,
                          "Label.background": PITCH, "Label.foreground": "white",
                          "Button.background": CLICK, "Button.foreground": "#222222", "Button.activeBackground": CLICK_HOVER,
                          "Button.disabledForeground": "#5F6B65", "Button.relief": "flat", "Button.borderWidth": 0,
                          "Button.highlightThickness": 0, "Button.cursor": "hand2", "Button.padX": 14, "Button.padY": 6,
                          "Scrollbar.background": FAINT_LINE, "Scrollbar.activeBackground": CLICK, "Scrollbar.troughColor": HAND,
                          "Scrollbar.relief": "flat", "Scrollbar.borderWidth": 0, "Scrollbar.elementBorderWidth": 1,
                          "Scrollbar.activeRelief": "flat", "Scrollbar.highlightThickness": 0,
                          "Listbox.background": HAND, "Listbox.foreground": "white", "Listbox.selectBackground": CLICK,
                          "Listbox.selectForeground": "#222222", "Listbox.relief": "flat"}.items():
        root.option_add("*" + option, value)

LAST_TACTIC = "Last Tactic"  # where played tactics are shown: not a real place of the game

def enable_button(button, enabled):
    button.configure(state="normal" if enabled else "disabled", background=CLICK if enabled else DISABLED, cursor="hand2" if enabled else "arrow")

def configure_style(style):
    style.theme_use("default")  # the themes of Windows and Mac ignore the colors of the buttons
    style.configure("Attack.TButton", background="lightcoral", foreground="darkred", font=scaled_font(8, "bold"))
    style.configure("BigAttack.TButton", background=STAT_COLOR["Attack"][1], relief="flat", foreground="darkred", font=("Arial", 24, "bold"))
    style.map("Attack.TButton", background=[("disabled", "mistyrose")], foreground=[("disabled", "darkred")])
    style.configure("Defense.TButton", background="greenyellow", foreground="darkgreen", font=scaled_font(8, "bold"))
    style.configure("BigDefense.TButton", background=STAT_COLOR["Defense"][1], relief="flat", foreground="darkgreen", font=("Arial", 24, "bold"))
    style.map("Defense.TButton", background=[("disabled", "mintcream")], foreground=[("disabled", "darkgreen")])

    style.configure("Pitch.TFrame", background=PITCH)
    style.configure("End.TButton", background=CLICK, font=("Arial", 14, "bold"), relief="flat")
    style.map("End.TButton", background=[("active", CLICK_HOVER)])

    # Stats on a card: black as printed, green if higher, red if lower. Brighter if they can be clicked
    for kind in ("Attack", "Defense"):
        for change, color, size in (("Same", "#222222", 15), ("Up", "#006400", 17), ("Down", "#A00000", 17)):
            name = f"{change}.{kind}.TButton"
            pale, bright = STAT_COLOR[kind]
            style.configure(name, background=bright, foreground=color, font=scaled_font(size, "bold"), relief="flat", borderwidth=0, padding=2)
            style.map(name, foreground=[("disabled", color)], background=[("disabled", pale), ("active", "white")])

    # Lists: dark, like the board
    style.configure("Treeview", background=HAND, fieldbackground=HAND, foreground="white", borderwidth=0)
    style.map("Treeview", background=[("selected", CLICK)], foreground=[("selected", "#222222")])
    style.configure("Treeview.Heading", background=OWN, foreground="white", relief="flat", font=("Arial", 10, "bold"))
    style.map("Treeview.Heading", background=[("active", OWN)])

    # Windows listing the cards of a place: the rows don't follow the size of the font by themselves
    style.configure("Cards.Treeview", font=("Arial", 11), rowheight=Font(family="Arial", size=11).metrics("linespace") + 6)
    style.configure("Cards.Treeview.Heading", font=("Arial", 11, "bold"))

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

# Cards of each identity in a deck made with the deck builder: 30 in total
CARDS_PER_IMPORTANCE = {"main": 15, "secondary": 9, "splash": 6}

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
    text_widget.tag_configure("bold", font=scaled_font(10, "bold"))
    for word in list_words:
        apply_bold_to_word(word, text_widget)

def get_screen_size(root):
    """Size of the screen. With several monitors side by side, some systems give their total
    width: the result is never wider than 16:9, so that the window fits on one of them."""
    height = root.winfo_screenheight()
    return min(root.winfo_screenwidth(), round(height * 16 / 9)), height

def initialize():
    root = Tk()
    # Linux: otherwise every new widget waits for the keyboard input method (ibus...), about 10 ms
    # each, so cards appear slowly. The only loss is accents typed with dead keys or compose.
    root.tk.call("tk", "useinputmethods", False)
    root.columnconfigure(0, weight=1)
    root.rowconfigure(0, weight=1)
    root.title("GOAL: The Card Game")
    apply_theme(root)
    # Never displayed: they keep the default fonts loaded. Otherwise Tk loads them again for each
    # new Label or Text, even if it is given another font, which takes most of the time to draw a card.
    Label(root)
    Text(root)
    content = ttk.Frame(root, style="Pitch.TFrame")
    content.grid(column=0, row=0, sticky=(N, S, E, W))
    content.columnconfigure(0, weight=1)
    content.rowconfigure(0, weight=1)
    content.rowconfigure(1, weight=1)
    content.rowconfigure(2, weight=1)
    style = ttk.Style()
    configure_style(style)
    
    screen_width, screen_height = get_screen_size(root)

    return root, content, screen_width, screen_height
