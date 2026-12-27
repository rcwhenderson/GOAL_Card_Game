from tkinter import *
from tkinter import ttk
import numpy as np
import json
from tools import (pos, scaled_font, dict_ID_color, dict_ID_dark, dict_rare_color, enable_button, LAST_ROUND, STAT_COLOR,
                   LINE, FAINT_LINE, CLICK, DISABLED)
from animations import Glow, GLOW_COLOR

LINE_WIDTH = 4  # white lines around the places

class GraphicPlace:
    def __init__(self, Gameboard, frame, background, row, column, width, height, name):
        self.Gameboard = Gameboard
        self.frame = frame
        self.background = background
        self.row = row
        self.column = column
        self.width = width
        self.height = height
        self.name = name
        self.display()
        self.list_gridded = []

    def display(self):
        self.graphic = Frame(self.frame, borderwidth=1, relief="flat", highlightthickness=LINE_WIDTH, highlightbackground=LINE, highlightcolor=LINE, background=self.background, width=self.width, height=self.height)
        self.graphic.grid_propagate(False)
        self.graphic.grid(column=self.column, row=self.row, sticky=(N, S, E, W), padx=5, pady=5)
        
    def resize(self, width, height):
        self.width = width
        self.height = height
        self.graphic.configure(width=width, height=height)
        for card in self:
            card.resize()

    def __len__(self):
        return len(self.list_gridded)

    def __iter__(self):
        return self.list_gridded.__iter__()

    def __getitem__(self, key):
        return self.list_gridded[key]

FIELD_SIZE = 5  # players a team can have on the field

class FieldPlace(GraphicPlace):
    """A field row sized for exactly FIELD_SIZE cards, centred, with an outlined slot
    wherever there is no player, so a full field is obvious at a glance."""
    def __init__(self, Gameboard, frame, background, row, column, name):
        super().__init__(Gameboard, frame, background, row, column, *self.compute_size(Gameboard), name)

    def compute_size(self, Gameboard):
        return FIELD_SIZE * (Gameboard.card_width + 10) + 20, Gameboard.place_height  # cards are gridded with padx=5, plus the frame border

    def resize(self):
        super().resize(*self.compute_size(self.Gameboard))
        for slot in self.slots:
            slot.configure(width=self.Gameboard.card_width, height=self.Gameboard.card_height)

    def display(self):
        self.graphic = Frame(self.frame, borderwidth=1, relief="flat", highlightthickness=LINE_WIDTH, highlightbackground=LINE, highlightcolor=LINE, background=self.background, width=self.width, height=self.height)
        self.graphic.grid_propagate(False)
        # N+S only: keeps its own width and stays centred instead of stretching to the hand's width
        self.graphic.grid(column=self.column, row=self.row, sticky=(N, S), padx=5, pady=5)
        self.slots = []
        for i in range(FIELD_SIZE):
            slot = Frame(self.graphic, width=self.Gameboard.card_width, height=self.Gameboard.card_height,
                         background=self.background, borderwidth=0, highlightthickness=1, highlightbackground=FAINT_LINE)
            slot.grid(column=i, row=0, padx=5, pady=5)
            slot.lower()  # cards placed in the same cell are drawn on top of it
            self.slots.append(slot)
        # Totals used for scoring, in the empty space on the left of the field
        totals = Frame(self.frame, background=self.background, borderwidth=0, highlightthickness=LINE_WIDTH, highlightbackground=LINE)
        totals.grid(column=self.column, row=self.row, sticky=W, padx=15)
        self.total_attack = self.create_total(totals, "ATK", "#FF9C8C", 0)
        self.total_defense = self.create_total(totals, "DEF", "#9BE3A6", 2)

    def create_total(self, box, title, color, row):
        variable = IntVar(value=0)
        Label(box, text=title, background=self.background, foreground=color, font=scaled_font(14, "bold")).grid(row=row, column=0, padx=10, pady=(5, 0))
        Label(box, textvariable=variable, background=self.background, foreground=color, font=scaled_font(30, "bold"), width=3).grid(row=row + 1, column=0, padx=10, pady=(0, 5))
        return variable

    def refresh_totals(self):
        """Attack of the attacking players, defense of the defending ones."""
        self.total_attack.set(sum(card.attack.get() for card in self if card.position == pos.attack))
        self.total_defense.set(sum(card.defense.get() for card in self if card.position == pos.defense))

class LastTactic(GraphicPlace):
    """Shows the last tactic a team played, in the empty space on the right of its field."""
    def __init__(self, Gameboard, frame, background, row, column, name):
        super().__init__(Gameboard, frame, background, row, column, Gameboard.card_width + 18, Gameboard.card_height + 18, name)

    def display(self):
        self.graphic = Frame(self.frame, background=self.background, width=self.width, height=self.height, highlightthickness=LINE_WIDTH, highlightbackground=LINE)
        self.graphic.grid_propagate(False)
        self.graphic.grid(column=self.column, row=self.row, sticky=E)
        self.slot = Frame(self.graphic, width=self.Gameboard.card_width, height=self.Gameboard.card_height,
                          background=self.background, borderwidth=0, highlightthickness=1, highlightbackground=FAINT_LINE)
        self.slot.grid(column=0, row=0, padx=5, pady=5)
        Label(self.slot, text="Last tactic", background=self.background, foreground="#9DBBAA", font=scaled_font(11)).place(relx=0.5, rely=0.5, anchor="center")

    def resize(self):
        super().resize(self.Gameboard.card_width + 18, self.Gameboard.card_height + 18)
        self.slot.configure(width=self.Gameboard.card_width, height=self.Gameboard.card_height)

    def show(self, card):
        for old_card in list(self):
            old_card.remove_from_place()
            old_card.graphic.destroy()
        card.action_effect = lambda: None  # only there to be read: clicking it does nothing
        card.move_to(self)

class PileList(Frame):
    """Title, number of cards and list of the cards of a pile. The mouse wheel scrolls it, and the
    card under the mouse is shown in full."""
    def __init__(self, parent, place_name, background, Gameboard, title_size=13):
        super().__init__(parent, background=background)
        self.Gameboard = Gameboard
        self.place_name = place_name  # like "Friendly Bench"
        self.title = place_name.split()[-1]
        self.cards = []  # as described by the server, in the order of the list
        self.preview = None  # the card shown in full
        self.preview_index = None
        self.grid_propagate(False)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self.header = Label(self, background=background, font=scaled_font(title_size, "bold"), anchor="w")
        self.header.grid(row=0, column=0, sticky=(E, W), padx=4)
        self.more = Canvas(self, width=10, height=14, background=background, highlightthickness=0)  # arrows if the list can be scrolled
        self.more.grid(row=0, column=1, sticky=E, padx=(0, 4))
        self.text = Text(self, width=1, height=1, wrap="none", background=background, borderwidth=0, highlightthickness=0,
                         font=scaled_font(9, "bold"), cursor="arrow", padx=0, pady=0, spacing1=2, spacing3=2, state="disabled")
        self.text.grid(row=1, column=0, columnspan=2, sticky=(N, S, E, W), padx=4, pady=(0, 3))
        for identity, color in dict_ID_dark.items():
            for rarity, text_color in dict_rare_color.items():
                self.text.tag_configure(identity + rarity, background=color, foreground=text_color, lmargin1=5)
        for kind, stat in (("Attack", "attack"), ("Defense", "defense")):
            self.text.tag_configure(stat, background=STAT_COLOR[kind][0], foreground="#222222")
        self.text.tag_configure("gap", font=("Arial", -2), spacing1=0, spacing3=0)  # thin empty line between two cards
        for event in ("<Button-1>", "<B1-Motion>", "<Double-Button-1>", "<Triple-Button-1>"):
            self.text.bind(event, lambda event: "break")  # no selection of the text
        self.text.bind("<Motion>", lambda event: self.show_preview(event.y))
        self.text.bind("<Leave>", lambda event: self.hide_preview())
        self.text.bind("<Configure>", lambda event: self.refresh())
        self.text.configure(yscrollcommand=self.on_scroll)
        self.refresh()

    def set_cards(self, cards):
        """The first card of the bench is the next to come back. The other piles show the last one first."""
        self.cards = list(cards) if self.title == "Bench" else cards[::-1]
        self.refresh()

    def refresh(self):
        self.hide_preview()
        self.header.configure(text=f"{self.title} ({len(self.cards)})")
        position = self.text.yview()[0]
        self.text.configure(state="normal")
        self.text.delete("1.0", END)
        # Name after the cost, stats against the right edge in the colors they have on the cards
        width, font = self.text.winfo_width(), scaled_font(9, "bold")
        name_start = 5 + font.measure("00 ")
        self.text.configure(tabs=(name_start, "left", max(width - 1, name_start + 1), "right"))
        for index, card in enumerate(self.cards):
            if index > 0:
                self.text.insert(END, "\n\n", ("gap",))
            tag = card["ID"] + card["rare"]
            attack, defense = (f" {card[stat]} " if stat in card else "" for stat in ("attack", "defense"))
            name = self.shorten(card["name"], font, width - name_start - font.measure(attack + defense) - 4)
            self.text.insert(END, f"{card['cost']}\t{name}\t", tag, attack, "attack", defense, "defense")
        self.text.configure(state="disabled")
        self.text.yview_moveto(position)

    def shorten(self, name, font, room):
        """Cut without an ellipsis character: some versions of Tk on Linux can't draw it."""
        while name and font.measure(name) > room:
            name = name[:-1]
        return name.rstrip()

    def on_scroll(self, first, last):
        self.hide_preview()
        up, down = float(first) > 0, float(last) < 1
        self.more.delete("all")
        if up:
            self.more.create_polygon(0, 6, 10, 6, 5, 0, fill="white")
        if down:
            self.more.create_polygon(0, 8, 10, 8, 5, 14, fill="white")

    def show_preview(self, y):
        """Show in full the card at this height of the list, on the left of it."""
        index = (int(self.text.index(f"@0,{y}").split(".")[0]) - 1) // 2  # two lines per card
        last = self.text.dlineinfo("end-1c")  # None if it is not visible
        if index >= len(self.cards) or (last is not None and y >= last[1] + last[3]):
            self.hide_preview()
            return
        if index == self.preview_index:
            return
        self.hide_preview()
        board = self.Gameboard
        card = board.display_card_from_data({**self.cards[index], "position": pos.none})
        card.action_effect = lambda: None  # only there to be read
        card.add_gameboard(board)
        card.tkinter_display(board.root)
        self.preview, self.preview_index = card.graphic, index
        x = self.winfo_rootx() - board.root.winfo_rootx() - board.card_width - 12
        top = self.text.winfo_rooty() - board.root.winfo_rooty() + y - 40
        self.preview.place(x=x, y=max(0, min(top, board.root.winfo_height() - board.card_height - 8)))
        self.preview.lift()

    def hide_preview(self):
        self.preview_index = None
        if self.preview is not None:
            self.preview.destroy()
            self.preview = None

    def choose_card(self, list_cards, for_card_name, purpose, chosen):
        """Window to choose a card of this pile. purpose: what it is chosen for, chosen: names of
        the cards already chosen."""
        # Local variables, not attributes: two windows of the same pile can be open at once
        popup = Toplevel(self.Gameboard.root)
        popup.protocol("WM_DELETE_WINDOW", lambda: -999)
        self.Gameboard.open_window(popup)
        popup.title(f"{for_card_name}: choose a card to play")
        heading = Label(popup, text=f"{for_card_name}: {purpose}", font=("Arial", 13, "bold"), wraplength=500, justify=LEFT)
        heading.grid(row=0, column=0, columnspan=2, sticky=W, padx=10, pady=(10, 5))
        if chosen:
            names = "\n".join(f"{n + 1}. {name}" for n, name in enumerate(chosen))
            Label(popup, text=f"Already chosen, played in this order:\n{names}", font=("Arial", 11), justify=LEFT).grid(row=1, column=0, columnspan=2, sticky=W, padx=10, pady=(0, 5))
        table = self.create_table(popup, list_cards)
        ok_button = Button(popup, text="OK", font=("Arial", 12), command=self.create_OK_button_effect(for_card_name, popup, table, list_cards))
        ok_button.grid(row=4, column=0, columnspan=2, pady=10)

    def create_table(self, popup, list_cards):
        """One row per card, its index in list_cards being the row's id. The description of the
        selected card is shown below."""
        columns = (("Cost", 60, CENTER), ("Name", 260, W), ("Type", 90, CENTER), ("ATK", 60, CENTER), ("DEF", 60, CENTER))
        table = ttk.Treeview(popup, columns=[name for name, _, _ in columns], show="headings", height=10, selectmode="browse", style="Cards.Treeview")
        for name, width, anchor in columns:
            table.heading(name, text=name, anchor=anchor)
            table.column(name, width=width, anchor=anchor)
        for identity, color in dict_ID_color.items():
            table.tag_configure(identity, background=color, foreground="#222222")
        for i, card in enumerate(list_cards):
            # Tactics have no stats
            table.insert("", END, iid=str(i), tags=(card["ID"],),
                         values=(card["cost"], card["name"], card["type"].capitalize(), card.get("attack", "-"), card.get("defense", "-")))
        table.grid(row=2, column=0, sticky=(N, S, E, W))
        scrollbar = Scrollbar(popup, orient=VERTICAL, command=table.yview)
        scrollbar.grid(row=2, column=1, sticky=(N, S))
        table.configure(yscrollcommand=scrollbar.set)
        popup.grid_rowconfigure(2, weight=1)
        popup.grid_columnconfigure(0, weight=1)
        # Fixed height, so that the window keeps its size when another card is selected
        description = Label(popup, text="", font=("Arial", 11), height=4, wraplength=500, justify=LEFT)
        description.grid(row=3, column=0, columnspan=2, sticky=(E, W), padx=10)

        def show_description(event):
            if table.selection():
                description.configure(text=list_cards[int(table.selection()[0])]["descript"])

        table.bind("<<TreeviewSelect>>", show_description)
        if list_cards:
            table.selection_set("0")
        return table

    def create_OK_button_effect(self, for_card_name, popup, table, list_cards):
        def OK_button_effect():
            selection = table.selection()
            if not selection:
                return  # a card has to be chosen
            card = list_cards[int(selection[0])]
            data = {"action": "chose_card_to_play", "number": card["number"], "place": self.place_name, "select_for": for_card_name}
            self.Gameboard.picking_card = False
            self.Gameboard.show_message("")
            self.Gameboard.refresh_rings()
            self.Gameboard.infos.refresh_button()
            self.Gameboard.send(data)
            popup.destroy()
        return OK_button_effect

class PilePlace(GraphicPlace):
    """Block showing one pile of the player."""
    def __init__(self, Gameboard, frame, background, row, column, width, height, name):
        super().__init__(Gameboard, frame, background, row, column, width, height, name)
        self.graphic.grid_rowconfigure(0, weight=1)
        self.graphic.grid_columnconfigure(0, weight=1)
        self.pile = PileList(self.graphic, name, background, Gameboard)
        self.pile.grid(column=0, row=0, sticky=(N, S, E, W))

class OpponentInfo(GraphicPlace):
    """Block showing the size of the opposing deck and the three opposing piles."""
    def __init__(self, Gameboard, frame, background, row, column, width, height, name):
        super().__init__(Gameboard, frame, background, row, column, width, height, name)
        self.graphic.grid_columnconfigure(0, weight=1)
        self.display_size = IntVar(value=0)
        deck = Label(self.graphic, background=background, font=scaled_font(11, "bold"), anchor="w")
        deck.grid(row=0, column=0, sticky=(E, W), padx=4)
        self.display_size.trace_add("write", lambda *_: deck.configure(text=f"Deck ({self.display_size.get()})"))
        self.display_size.set(0)
        self.piles = []
        for row, pile_name in enumerate(("Opposing Bench", "Opposing Hospital", "Opposing Exile"), 1):
            self.graphic.grid_rowconfigure(row, weight=1, uniform="piles")
            pile = PileList(self.graphic, pile_name, background, Gameboard, 11)
            pile.grid(row=row, column=0, sticky=(N, S, E, W))
            self.piles.append(pile)

class GraphicDeck(GraphicPlace):
    def __init__(self, Gameboard, frame, background, row, column, width, height, name, text_color, deck_name=""):
        super().__init__(Gameboard, frame, background, row, column, width, height, name)
        self.display_size = IntVar()
        self.display_size.set(0)
        self.text_color = text_color
        self.graphic.columnconfigure(0, weight=1)
        self.graphic.rowconfigure(0, weight=1)
        self.graphic.rowconfigure(2, weight=1)
        self.create_inside(deck_name)

    def create_inside(self, deck_name):
        self.text_deck = Label(self.graphic, text=self.name, background=self.background, foreground=self.text_color, font=scaled_font(10))
        self.text_deck.grid(column=0, row=0, sticky=S)
        self.deck_name = Label(self.graphic, text=deck_name, background=self.background, foreground=self.text_color, font=scaled_font(12, "bold"), wraplength=self.name_width())
        self.deck_name.grid(column=0, row=1)
        self.ncards = Label(self.graphic, textvariable=self.display_size, background=self.background, foreground=self.text_color, font=scaled_font(30, "bold"))
        self.ncards.grid(column=0, row=2)
        self.glow = Glow([self.graphic, self.text_deck, self.deck_name, self.ncards], self.background)

    def name_width(self):
        return max(self.width - 20, 1)  # long names continue on the next line

    def resize(self, width, height):
        super().resize(width, height)
        self.deck_name.configure(wraplength=self.name_width())

    def show_name(self, deck_name):
        self.deck_name.configure(text=deck_name)

N_EVENTS = 4  # recent events shown in the banner
# Background of the banner: something to choose, own turn, anything else
BANNER_COLOR = {"choose": "#FFD45E", "own": "#A9DDB0", "wait": "#C9D3CE"}

class Banner:
    """Top of the window: whose turn it is, which card is asking for something and what for, and
    what just happened. Its fonts keep their size, so that it never changes the size of the board."""
    def __init__(self, Gameboard, root):
        self.Gameboard = Gameboard
        self.graphic = Frame(root, borderwidth=0)
        self.graphic.grid_columnconfigure(2, weight=1)
        self.turn = Label(self.graphic, foreground="black", font=("Arial", 14, "bold"), anchor="w")
        self.turn.grid(row=0, column=0, padx=(10, 15), pady=(4, 0), sticky=W)
        self.card = Label(self.graphic, foreground="black", font=("Arial", 13, "bold"), padx=8, borderwidth=0, highlightthickness=1, highlightbackground=FAINT_LINE)
        self.card.grid(row=0, column=1, pady=(4, 0), sticky=W)
        self.card.grid_remove()
        self.text = Label(self.graphic, foreground="black", font=("Arial", 13), height=2, width=1, justify=LEFT, anchor="nw")
        self.text.grid(row=1, column=0, columnspan=3, padx=10, pady=(2, 4), sticky=(N, S, E, W))
        self.text.bind("<Configure>", lambda event: self.text.configure(wraplength=max(event.width - 10, 1)))
        self.events = []
        self.events_text = Label(self.graphic, font=("Arial", 10), height=N_EVENTS, width=44, justify=LEFT, anchor="sw", background="white", foreground="gray25", padx=6,
                                 highlightthickness=1, highlightbackground="gray55", highlightcolor="gray55")  # thin band, so that it shows while still empty
        self.events_text.grid(row=0, column=3, rowspan=2, padx=(0, 4), pady=4, sticky=(N, S, E))

    def show(self, text, source=None, context=""):
        """source: the card the text is about, as described by the server.
        context: which card of a list is being played, if any."""
        self.text.configure(text=f"{text} ({context})" if context else text)
        if source is None:
            self.card.grid_remove()
        else:
            self.card.configure(text=source["name"], background=dict_ID_color[source["ID"]])
            self.card.grid()

    def add_event(self, text):
        """The last one is at the bottom."""
        self.events = (self.events + [text])[-N_EVENTS:]
        self.events_text.configure(text="\n".join(self.events))

    def goal_value(self):
        """What a goal from attack is worth at the end of this round, without card effects."""
        board_round = self.Gameboard.round
        value = 0 if board_round == 1 else 2 if board_round >= LAST_ROUND else 1
        return f"goals worth {value}"

    def refresh(self):
        """Title and color for what is going on now."""
        board = self.Gameboard
        color = "wait"
        if board.game_over:
            title = "GAME OVER"
        elif board.mulliganing:
            title, color = "MULLIGAN", "choose"
        elif board.active_player is None:
            title = "WAITING"
        elif board.turn == "LC":
            title = f"LAST CHANCE (end of round {board.round}, {self.goal_value()})"
        else:
            own = board.active_player == board.player
            title = f"{'YOUR TURN' if own else 'OPPONENT\'S TURN'} ({board.turn} of round {board.round}, {self.goal_value()})"
            color = "own" if own else "wait"
        if board.is_choosing():
            color = "choose"
        self.turn.configure(text=title)
        for widget in (self.graphic, self.turn, self.text):
            widget.configure(background=BANNER_COLOR[color])

# Background of the infos panel for each goal difference (a 3-goal lead wins the game)
LEAD_COLOR = {-2: "#EFA294", -1: "#F3D2C8", 1: "#CFE8D0", 2: "#9AD3A0"}


class GenInfo(GraphicPlace):
    def __init__(self, Gameboard, frame, background, row, column, width, height, name):
        super().__init__(Gameboard, frame, background, row, column, width, height, name)
        self.display_score = IntVar()
        self.display_score.set(0)
        self.display_opp_score = IntVar()
        self.display_opp_score.set(0)
        self.display_thinking = StringVar()
        self.display_thinking.set("Thinking: 0/0")
        self.graphic.grid_rowconfigure(0, weight=1)
        self.graphic.grid_columnconfigure(0, weight=1)
        self.create_infos()
    
    def create_infos(self):
        self.general_info_button = Button(self.graphic, text="Please wait", state="disabled", background=DISABLED, command=self.action, font=scaled_font(14, "bold"), wraplength=max(self.width - 40, 1))
        self.general_info_button.grid(column=0, row=0, sticky=(N, S, E, W), columnspan=2, padx=8, pady=8)
        self.round_label = Label(self.graphic, foreground="black", background=self.background, font=scaled_font(15, "bold"))
        self.round_label.grid(column=0, row=1, columnspan=2, pady=(4, 2))
        self.turn_labels = {}  # the two turns of the round, in order, the current one being highlighted
        for row, turn in ((2, "1st"), (3, "2nd")):
            label = Label(self.graphic, borderwidth=2, font=scaled_font(12, "bold"))
            label.grid(column=0, row=row, columnspan=2, sticky=(E, W), padx=6, pady=1)
            self.turn_labels[turn] = label
        own_title = Label(self.graphic, text="You", background=self.background, foreground="darkgreen", font=scaled_font(10))
        own_title.grid(column=0, row=5)
        opponent_title = Label(self.graphic, text="Opponent", background=self.background, foreground="darkred", font=scaled_font(10))
        opponent_title.grid(column=1, row=5)
        friendly_score = Label(self.graphic, textvariable=self.display_score, background=self.background, foreground="darkgreen", font=scaled_font(28, "bold"))
        friendly_score.grid(column=0, row=6, sticky=(E, W))
        opposing_score = Label(self.graphic, textvariable=self.display_opp_score, background=self.background, foreground="darkred", font=scaled_font(28, "bold"))
        opposing_score.grid(column=1, row=6, sticky=(E, W))
        friendly_thinking = Label(self.graphic, textvariable=self.display_thinking, background=self.background, foreground="darkblue", font=scaled_font(12, "bold"))
        friendly_thinking.grid(column=0, row=7, columnspan=2)
        self.graphic.grid_columnconfigure(1, weight=1)
        self.refresh_turn()
        self.button_glow = Glow([self.general_info_button], CLICK)
        self.score_glow = Glow([friendly_score], self.background)
        self.opp_score_glow = Glow([opposing_score], self.background)
        self.lead_widgets = [self.graphic, self.round_label, own_title, opponent_title, friendly_thinking]

    def update_scores(self, own, opponent):
        """Color the panel by who leads, then flash the score that changed: green for good news, red for bad."""
        self.show_lead(own - opponent)
        for variable, new, glow, sign in ((self.display_score, own, self.score_glow, 1), (self.display_opp_score, opponent, self.opp_score_glow, -1)):
            change = (new - variable.get()) * sign
            variable.set(new)
            if change != 0:
                glow.start(GLOW_COLOR["gain" if change > 0 else "loss"], duration_ms=2400, times=3)

    def resize(self, width, height):
        super().resize(width, height)
        self.general_info_button.configure(wraplength=max(width - 40, 1))

    def show_lead(self, lead):
        """Green when ahead, red when behind, stronger at 2 goals: one more ends the game."""
        color = LEAD_COLOR.get(max(-2, min(lead, 2)), self.background)
        for widget in self.lead_widgets:
            widget.configure(background=color)
        for glow in (self.score_glow, self.opp_score_glow):
            glow.base_color = color  # the color the flashes come back to
            glow.set_color(color)

    def refresh_turn(self):
        """Who plays first and second this round, which of them is playing."""
        board = self.Gameboard
        started = board.round > 0
        if not started:
            text = "Mulligan"
        elif board.round > LAST_ROUND:
            text = f"Extra round {board.round}"
        else:
            text = f"Round {board.round}/{LAST_ROUND}"
        self.round_label.configure(text=text)
        for turn, label in self.turn_labels.items():
            who = "?" if not started else "You" if (turn == "1st") == (board.first_player == board.player) else "Opponent"
            current = started and turn == board.turn
            color = "gray85" if not current else "#5CB86B" if who == "You" else "salmon"
            label.configure(text=f"{turn}: {who}", background=color, foreground="black" if current else "gray45", relief="flat")

    def button_state(self):
        """(text, enabled) of the button: what a click does right now. Must match action()."""
        board = self.Gameboard
        if board.game_over:
            return "Game over", False
        if board.mulliganing:
            return "End mulligan", True
        if board.targeting:
            _, _, have_to_select, button_text = board.target_request
            return ("Choose a target", False) if have_to_select else (button_text, True)
        if board.choosing_position:
            return "Cancel", True
        if board.picking_card:
            return "Choose a card", False
        if board.active_player == board.opposing_player:
            return "Opponent's turn", False
        if board.interactive and board.active_player == board.player:
            return "End turn", True
        return "Please wait", False

    def refresh_button(self):
        self.Gameboard.banner.refresh()
        text, enabled = self.button_state()
        button = self.general_info_button
        button.configure(text=text)
        # The color is only touched when the state changes, to leave a running glow alone
        if enabled != (button["state"] == "normal"):
            self.button_glow.stop()
            enable_button(button, enabled)

    def action(self):
        if self.Gameboard.paused:
            return
        if self.Gameboard.mulliganing:
            self.Gameboard.end_mulligan()
        elif self.Gameboard.targeting:
            self.Gameboard.submit_target(self.name, -999)
        elif self.Gameboard.choosing_position:
            self.Gameboard.submit_position(pos.none)
        elif self.Gameboard.interactive and self.Gameboard.active_player == self.Gameboard.player and not self.Gameboard.picking_card:
            self.confirm_end_turn()

    def confirm_end_turn(self):
        popup = Toplevel(self.Gameboard.root)
        popup.title("End turn")
        self.Gameboard.open_window(popup)

        def end_turn():
            popup.destroy()
            if self.Gameboard.is_choosing():
                return  # a card played just before asks for a choice: answer it first
            self.Gameboard.interactive = False
            self.refresh_button()
            self.Gameboard.send({"action": "info_button", "name": self.name})

        def give_up():
            popup.destroy()
            self.Gameboard.interactive = False
            self.refresh_button()
            self.Gameboard.send({"action": "give_up"})

        board = self.Gameboard
        if board.turn == "1st":
            consequence = "Your opponent then plays the 2nd turn of the round."
            if board.round == LAST_ROUND:
                consequence = "Your opponent then plays the 2nd turn of the last round.\nGoals from attack count double this round. If the score is tied after it, an extra round is played."
        elif board.round == 1:
            consequence = "This ends the round, without goals as it is the first one.\nYou also play first in the next round."
        elif board.round == LAST_ROUND:
            consequence = "This ends the last round: goals are counted, those from attack being worth double.\nIf the score is tied, an extra round is played and you play first."
        elif board.round > LAST_ROUND:
            consequence = "This ends the extra round: goals are counted, those from attack being worth double.\nIf the score is still tied, another one is played and you play first."
        else:
            consequence = "This ends the round: goals are counted.\nYou also play first in the next round."
        Label(popup, text=f"Are you sure you want to end your turn?\n{consequence}", font=("Arial", 14)).grid(row=0, column=0, columnspan=3, padx=30, pady=20)
        Button(popup, text="End turn", command=end_turn, font=("Arial", 12)).grid(row=1, column=0, padx=20, pady=(0, 20))
        Button(popup, text="Cancel", command=popup.destroy, font=("Arial", 12), background=DISABLED).grid(row=1, column=1, padx=20, pady=(0, 20))
        Button(popup, text="Give up", command=give_up, font=("Arial", 12), background="#D8432F", activebackground="#F08A78").grid(row=1, column=2, padx=20, pady=(0, 20))
            
