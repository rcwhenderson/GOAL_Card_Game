from tkinter import *
from tkinter import ttk
import numpy as np
from card_tools import *
import random

class Place:
    def __init__(self, Game, Owner):
        self.game = Game
        self.owner = Owner
        self.cards = np.array([])
        self.graphic = None

    def __iter__(self):
        return self.cards.__iter__()

    def __getitem__(self, key):
        return self.cards[key]

    def __len__(self):
        return len(self.cards)

    def add_card_base(self, card):
        self.cards = np.append(self.cards, card)
        card.place = self
        card.number = len(self) - 1
    
    def add_card(self, card):
        self.add_card_base(card)
        
    def remove_card_base(self, cardindex):
        if cardindex >= 0 and cardindex < len(self):
            self[cardindex].place = None
            self[cardindex].number = -999
            self.cards = np.delete(self.cards, cardindex)
            for i in range(len(self)):
                self[i].number = i
                
    def remove_card(self, cardindex):
        self.remove_card_base(cardindex)

    def add_card_to_frame(self, card):
        card.tkinter_display(self.graphic)
        card.graphic.grid(column=card.number, row=0, padx=5, pady=5, in_=self.graphic)

class Deck(Place):
    def __init__(self, Game, Owner):
        super().__init__(Game, Owner)
        self.display_size = IntVar()
        self.display_size.set(0)
        
    def draw(self, noglow=False, card_to_draw=None):
        def glow_effect(step):
            if step < 20:
                color_self = interpolate_color_round_trip("darkslateblue", "#7DF9FF", step, 20)
                if self.owner == self.game.friendly_player:
                    self.graphic.configure(bg=color_self)
                    self.text_deck.configure(bg=color_self)
                    self.ncards.configure(bg=color_self)
                self.game.frame.after(50, glow_effect, step + 1)
            else:
                if self.owner == self.game.friendly_player:
                    self.graphic.configure(bg="darkslateblue")
                    self.text_deck.configure(bg="darkslateblue")
                    self.ncards.configure(bg="darkslateblue")
        if not noglow:
            glow_effect(0)
        target_hand = self.game.friendly_hand if self.owner == self.game.friendly_player else self.game.opposing_hand
        target_exiled = self.game.friendly_exiled if self.owner == self.game.friendly_player else self.game.opposing_exiled
        target_field = self.game.friendly_field if self.owner == self.game.friendly_player else self.game.opposing_field
        if len(self) > 0:
            if card_to_draw == None:
                card = self[0]
            else:
                card = card_to_draw
            print("Player {} draws {}".format(self.owner, card.name))
            if len(target_hand) < 7:
                card.move_to(target_hand)
                for card_field in target_field:
                    if card_field in target_field:
                        card_field.effect(step.draw, card_field, self.game)
            else:
                card.move_to(target_exiled)
                for card_field in target_field:
                    if card_field in target_field:
                        card_field.effect(step.exile, card_field, self.game)

        glow_effect(0)

    def shuffle(self):
        np.random.shuffle(self.cards)
        for i, card in enumerate(self):
            card.number = i

    def add_card(self, card):
        self.add_card_base(card)
        self.display_size.set(len(self))

    def remove_card(self, cardindex):
        self.remove_card_base(cardindex)
        self.display_size.set(len(self))

    def display(self):
        if self.owner == self.game.friendly_player:
            parent_frame = self.game.frame
            place_column = 6
            place_row = 2
        else:
            parent_frame = self.game.opposing_box.popup
            place_column = 3
            place_row = 0
        deck_background = "darkslateblue" if self.owner == self.game.friendly_player else "mistyrose"
        deck_foreground = "white" if self.owner == self.game.friendly_player else "black"
        self.graphic = Frame(parent_frame, borderwidth=5, relief="sunken", background=deck_background, width=self.game.card_width, height=self.game.card_height)
        self.graphic.grid_propagate(False)
        self.graphic.grid(column=place_column, row=place_row, sticky=(N, S, E, W), padx=5, pady=5)
        name_deck = self.game.P1_deck if self.owner == "P1" else self.game.P2_deck
        text_content = "Deck: {}".format(name_deck) if self.owner == self.game.friendly_player else "Opposing deck"
        self.text_deck = Label(self.graphic, text=text_content, background=deck_background, foreground=deck_foreground)
        self.text_deck.grid(column=0, row=0)
        self.ncards = Label(self.graphic, textvariable=self.display_size, background=deck_background, foreground=deck_foreground)
        self.ncards.grid(column=0, row=1)
        self.graphic.columnconfigure(0, weight=1)
        self.graphic.rowconfigure(0, weight=1)
        self.graphic.rowconfigure(1, weight=1)
        self.graphic.rowconfigure(2, weight=1)

class Hand(Place):
    def __init__(self, Game, Owner):
        super().__init__(Game, Owner)

    def add_card(self, card):
        self.add_card_base(card)
        if self.owner == self.game.friendly_player:
            self.add_card_to_frame(card)

    def remove_card(self, cardindex):
        if cardindex >= 0 and cardindex < len(self):
            if self.owner == self.game.friendly_player:
                self[cardindex].graphic.destroy()
            self.remove_card_base(cardindex)
            for i in range(len(self)):
                self[i].graphic.grid(column=self[i].number, row=0, padx=5, pady=5, in_=self.graphic)

    def display(self):
        self.graphic = Frame(self.game.frame, borderwidth=5, relief="sunken", background="lavender", width=self.game.hand_width, height=self.game.hand_height)
        self.graphic.grid_propagate(False)
        self.graphic.grid(column=0, row=2, sticky=(N, S, E, W), columnspan=5, padx=5, pady=5)
        for card in self:
            self.add_card_to_frame(card)

    def exile(self):
        if len(self) > 0:
            target_exiled = self.game.friendly_exiled if self.owner == self.game.friendly_player else self.game.opposing_exiled
            target_field = self.game.friendly_field if self.owner == self.game.friendly_player else self.game.opposing_field
            cancel_status = self.game.no_cancel
            self.game.no_cancel = True
            to_exile = until_target_in(self.game, [self], self.owner, "Choose card to exile")
            self.game.no_cancel = cancel_status
            if not to_exile == None:
                to_exile.move_to(target_exiled)
                for card_field in target_field:
                    if card_field in target_field:
                        card_field.effect(step.exile, card_field, self.game)

class Field(Place):
    def __init__(self, Game, Owner):
        super().__init__(Game, Owner)

    def add_card(self, card):
        self.add_card_base(card)
        self.add_card_to_frame(card)
    
    def remove_card(self, cardindex):
        if cardindex >= 0 and cardindex < len(self):
            self[cardindex].graphic.destroy()
            self[cardindex].graphic = None
            self.remove_card_base(cardindex)
            for i in range(len(self)):
                self[i].graphic.grid(column=self[i].number, row=0, padx=5, pady=5, in_=self.graphic)

    def display(self):
        if self.owner == self.game.friendly_player:
            place_column = 0
            place_row = 1
            style_field = "Friendly.TFrame"
        else:
            place_column = 0
            place_row = 0
            style_field = "Opposing.TFrame"
        self.graphic = ttk.Frame(self.game.frame, borderwidth=5, relief="sunken", style=style_field, width=self.game.hand_width, height=self.game.hand_height)
        self.graphic.grid_propagate(False)
        self.graphic.grid(column=place_column, row=place_row, sticky=(N, S, E, W), columnspan=5, padx=5, pady=5)
        self.graphic.columnconfigure(0, weight=1)
        self.graphic.columnconfigure(1, weight=1)
        self.graphic.columnconfigure(2, weight=1)
        self.graphic.columnconfigure(3, weight=1)
        self.graphic.columnconfigure(4, weight=1)
        self.graphic.rowconfigure(0, weight=1)
        for card in self:
            self.add_card_to_frame(card)

class Place_small_display(Place):
    def __init__(self, Game, Owner):
        super().__init__(Game, Owner)
        self.chose = IntVar()
        self.chose.set(0)
        self.opposing_place_row = 0
        self.opposing_background = "mistyrose"
        self.opposing_button_style = "Opposing.TButton"

    def display(self):
        if self.owner == self.game.friendly_player:
            parent_frame = self.game.frame
            place_column = self.friendly_place_column
            place_row = self.friendly_place_row
            background = self.friendly_background
            button_text = self.friendly_button_text
            button_style = self.friendly_button_style
        else:
            parent_frame = self.game.opposing_box.popup
            place_column = self.opposing_place_column
            place_row = self.opposing_place_row
            background = self.opposing_background
            button_text = self.opposing_button_text
            button_style = self.opposing_button_style
        self.graphic = Frame(parent_frame, borderwidth=5, relief="sunken", background=background, width=self.game.card_width, height=self.game.card_height)
        self.graphic.grid_propagate(False)
        self.graphic.grid_rowconfigure(0, weight=1)
        self.graphic.grid_columnconfigure(0, weight=1)
        self.graphic.grid(column=place_column, row=place_row, sticky=(N, S, E, W), padx=5, pady=5)
        friendly_bench_button = ttk.Button(self.graphic, text=button_text, style=button_style, command=self.show)
        friendly_bench_button.grid(column=0, row=0, sticky=(N, S, E, W))
        self.graphic.bind('<Enter>', lambda e: friendly_bench_button.configure(text="Click to see"))
        self.graphic.bind('<Leave>', lambda e: friendly_bench_button.configure(text=button_text))

    def show(self, to_choose=False):
        if self.owner == self.game.friendly_player:
            background = self.friendly_background
            button_style = self.friendly_button_style
        else:
            background = self.opposing_background_bench
            button_style = self.opposing_button_style
        self.popup = Toplevel(self.game.root, background=background)
        self.popup.protocol("WM_DELETE_WINDOW", lambda: -999)
        list_of_cards = [f"{card.cost.get()}: {card.name} ({card.attack.get()};{card.defense.get()})" if card.__class__.__name__ != "Tactic" else f"{card.cost.get()}: {card.name}" for card in self]
        self.list_var = StringVar(value=list_of_cards)
        if list_of_cards == []:
            self.listbox = Listbox(self.popup, height=10, listvariable=self.list_var, background=background)
        else:
            self.listbox = Listbox(self.popup, height=10, listvariable=self.list_var, width=len(max(list_of_cards, key=len)), background=background)
        self.listbox.grid(row=0, column=0)
        if to_choose:
            ok_button = ttk.Button(self.popup, text="OK", command=self.OK_button_effect, style=button_style)
            ok_button.grid(row=1, column=0)
        else:
            close_button = ttk.Button(self.popup, text="Close", command=self.popup.destroy, style=button_style)
            close_button.grid(row=1, column=0)
    
    def OK_button_effect(self):
        self.chose.set(1)
        self.chose.set(0)

class Bench(Place_small_display):
    def __init__(self, Game, Owner):
        super().__init__(Game, Owner)
        self.friendly_place_column = 6
        self.friendly_place_row = 1
        self.friendly_background = "honeydew"
        self.friendly_button_text = "Friendly Bench"
        self.friendly_button_style = "Friendly.TButton"
        self.opposing_place_column = 0
        self.opposing_button_text = "Opposing Bench"

class Hospital(Place_small_display):
    def __init__(self, Game, Owner):
        super().__init__(Game, Owner)
        self.friendly_place_column = 7
        self.friendly_place_row = 1
        self.friendly_background = "honeydew"
        self.friendly_button_text = "Friendly Hospital"
        self.friendly_button_style = "Friendly.TButton"
        self.opposing_place_column = 1
        self.opposing_button_text = "Opposing Hospital"

class Exiled(Place_small_display):
    def __init__(self, Game, Owner):
        super().__init__(Game, Owner)
        self.friendly_place_column = 7
        self.friendly_place_row = 2
        self.friendly_background = "skyblue"
        self.friendly_button_text = "Friendly Exile"
        self.friendly_button_style = "Exile.TButton"
        self.opposing_place_column = 2
        self.opposing_button_text = "Opposing Exile"