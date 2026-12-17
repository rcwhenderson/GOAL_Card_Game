from tkinter import *
from tkinter import ttk
import numpy as np
import json
from tools import pos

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
        self.graphic = Frame(self.frame, borderwidth=5, relief="sunken", background=self.background, width=self.width, height=self.height)
        self.graphic.grid_propagate(False)
        self.graphic.grid(column=self.column, row=self.row, sticky=(N, S, E, W), padx=5, pady=5)
        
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
    def __init__(self, Gameboard, frame, background, row, column, height, name):
        width = FIELD_SIZE * (Gameboard.card_width + 10) + 20  # cards are gridded with padx=5, plus the frame border
        super().__init__(Gameboard, frame, background, row, column, width, height, name)

    def display(self):
        self.graphic = Frame(self.frame, borderwidth=5, relief="sunken", background=self.background, width=self.width, height=self.height)
        self.graphic.grid_propagate(False)
        # N+S only: keeps its own width and stays centred instead of stretching to the hand's width
        self.graphic.grid(column=self.column, row=self.row, sticky=(N, S), padx=5, pady=5)
        for i in range(FIELD_SIZE):
            slot = Frame(self.graphic, width=self.Gameboard.card_width, height=self.Gameboard.card_height,
                         background=self.background, borderwidth=2, relief="groove")
            slot.grid(column=i, row=0, padx=5, pady=5)
            slot.lower()  # cards placed in the same cell are drawn on top of it

class ButtonPlace(GraphicPlace):
    def __init__(self, Gameboard, frame, background, row, column, width, height, name):
        super().__init__(Gameboard, frame, background, row, column, width, height, name)
        self.graphic.grid_rowconfigure(0, weight=1)
        self.graphic.grid_columnconfigure(0, weight=1)
        self.create_button()
    
    def create_button(self):
        self.button = Button(self.graphic, text=self.name, background=self.background, command=self.action)
        self.button.grid(column=0, row=0, sticky=(N, S, E, W))
        self.graphic.bind('<Enter>', lambda e: self.button.configure(text="Click to see"))
        self.graphic.bind('<Leave>', lambda e: self.button.configure(text=self.name))
    
    def show(self, list_cards, to_choose=False, for_card_name=""):
        # Local variables, not attributes: two windows of the same place can be open at once
        popup = Toplevel(self.Gameboard.root, background=self.background)
        popup.protocol("WM_DELETE_WINDOW", lambda: -999)
        popup.title(f"{for_card_name}: choose a card to play" if to_choose else self.name)
        width = max([len(card) for card in list_cards], default=20) + 2
        listbox = Listbox(popup, height=10, listvariable=StringVar(value=list_cards), width=width, background=self.background)
        listbox.grid(row=0, column=0)
        if to_choose:
            popup.transient(self.Gameboard.root)
            popup.lift()
            if list_cards:
                listbox.selection_set(0)
            ok_button = Button(popup, text="OK", command=self.create_OK_button_effect(for_card_name, popup, listbox), background=self.background)
            ok_button.grid(row=1, column=0)
        else:
            close_button = Button(popup, text="Close", command=popup.destroy, background=self.background)
            close_button.grid(row=1, column=0)
            
    def create_OK_button_effect(self, for_card_name, popup, listbox):
        def OK_button_effect():
            selection = listbox.curselection()
            if not selection:
                return  # a card has to be chosen
            data = {"action": "chose_card_to_play", "card": listbox.get(selection[0]), "place": self.name, "select_for": for_card_name}
            self.Gameboard.send(data)
            popup.destroy()
        return OK_button_effect
    
    def action(self):
        data = {"action": "show_button", "name": self.name}
        self.Gameboard.send(data)

class OpponentInfo(ButtonPlace):
    def __init__(self, Gameboard, frame, background, row, column, width, height, name):
        super().__init__(Gameboard, frame, background, row, column, width, height, name)

    def create_button(self):
        self.button = Button(self.graphic, text=self.name, background=self.background, command=self.show)
        self.button.grid(column=0, row=0, sticky=(N, S, E, W))
        self.graphic.bind('<Enter>', lambda e: self.button.configure(text="Click to see"))
        self.graphic.bind('<Leave>', lambda e: self.button.configure(text=self.name))

    def show(self):
        self.popup = Toplevel(self.Gameboard.root)
        self.popup.protocol("WM_DELETE_WINDOW", lambda: -999)
        self.popup.title("Opposing Team Infos")
        self.popup.configure(bg="lightcoral")
        self.opposing_bench = ButtonPlace(self.Gameboard, self.popup, "lightcoral", 0, 0, self.Gameboard.card_width, self.Gameboard.hand_height, "Opposing Bench")
        self.opposing_hospital = ButtonPlace(self.Gameboard, self.popup, "lightcoral", 0, 1, self.Gameboard.card_width, self.Gameboard.hand_height, "Opposing Hospital")
        self.opposing_exile = ButtonPlace(self.Gameboard, self.popup, "lightcoral", 0, 2, self.Gameboard.card_width, self.Gameboard.hand_height, "Opposing Exile")
        self.opposing_deck = GraphicDeck(self.Gameboard, self.popup, "lightcoral", 0, 3, self.Gameboard.card_width, self.Gameboard.hand_height, "Opposing Deck", "black")
        self.Gameboard.dict_places["Opposing Bench"] = self.opposing_bench
        self.Gameboard.dict_places["Opposing Hospital"] = self.opposing_hospital
        self.Gameboard.dict_places["Opposing Exile"] = self.opposing_exile
        self.Gameboard.dict_places["Opposing Deck"] = self.opposing_deck
        # The answer ("deck_size") updates self.opposing_deck when it arrives.
        self.Gameboard.send({"action": "get_deck_size", "player": self.Gameboard.opposing_player})
        close_button = Button(self.popup, text="Close", command=self.popup.destroy, background="lightcoral")
        close_button.grid(row=1, column=0, columnspan=4)        

class GraphicDeck(GraphicPlace):
    def __init__(self, Gameboard, frame, background, row, column, width, height, name, text_color):
        super().__init__(Gameboard, frame, background, row, column, width, height, name)
        self.display_size = IntVar()
        self.display_size.set(0)
        self.text_color = text_color
        self.graphic.columnconfigure(0, weight=1)
        self.graphic.rowconfigure(0, weight=1)
        self.graphic.rowconfigure(1, weight=1)
        self.create_inside()

    def create_inside(self):
        self.text_deck = Label(self.graphic, text=self.name, background=self.background, foreground=self.text_color)
        self.text_deck.grid(column=0, row=0)
        self.ncards = Label(self.graphic, textvariable=self.display_size, background=self.background, foreground=self.text_color)
        self.ncards.grid(column=0, row=1)

class GenInfo(GraphicPlace):
    def __init__(self, Gameboard, frame, background, row, column, width, height, name):
        super().__init__(Gameboard, frame, background, row, column, width, height, name)
        self.display_score = IntVar()
        self.display_score.set(0)
        self.display_opp_score = IntVar()
        self.display_opp_score.set(0)
        self.display_thinking = StringVar()
        self.display_thinking.set("0/0")
        self.display_turn = StringVar()
        player_abrev = "P1"  if self.Gameboard.player == "Player 1" else "P2"
        self.display_turn.set(f"R0 {player_abrev} (1st)")
        self.graphic.grid_rowconfigure(0, weight=1)
        self.graphic.grid_columnconfigure(0, weight=1)
        self.create_infos()
    
    def create_infos(self):
        self.general_info_button = Button(self.graphic, text="End turn", background=self.background, command=self.action)
        self.general_info_button.grid(column=0, row=0, sticky=(N, S, E, W), columnspan=2)
        self.text_instructions = Text(self.graphic, background=self.background, height=5, width=40, wrap="word", font=("Arial", 15), padx=5, pady=5)
        self.text_instructions.tag_configure("center", justify='center')
        self.text_instructions.tag_add("center", 1.0, END)
        self.text_instructions.insert(1.0, "Try to play a card")
        self.text_instructions['state'] = 'disabled'
        self.text_instructions.grid(column=0, row=1, columnspan=2)
        friendly_score = Label(self.graphic, textvariable=self.display_score, background=self.background, foreground="darkgreen", font=("Arial", 12, "bold"))
        friendly_score.grid(column=0, row=2, sticky=(E, W))
        opposing_score = Label(self.graphic, textvariable=self.display_opp_score, background=self.background, foreground="darkred", font=("Arial", 12, "bold"))
        opposing_score.grid(column=1, row=2, sticky=(E, W))
        friendly_thinking = Label(self.graphic, textvariable=self.display_thinking, background=self.background, foreground="darkblue", font=("Arial", 12, "bold"))
        friendly_thinking.grid(column=0, row=3)
        turn_number = Label(self.graphic, textvariable=self.display_turn, background=self.background, foreground="darkblue", font=("Arial", 12, "bold"))
        turn_number.grid(column=1, row=3)

    def update_instructions(self, text):
        self.text_instructions['state'] = 'normal'
        self.text_instructions.delete(1.0, END)
        self.text_instructions.insert(1.0, text)
        self.text_instructions['state'] = 'disabled'

    def action(self):
        if self.Gameboard.mulliganing:
            self.Gameboard.end_mulligan()
        elif self.Gameboard.targeting:
            self.Gameboard.submit_target(self.name, -999)
        elif self.Gameboard.choosing_position:
            self.Gameboard.submit_position(pos.none)
        elif self.Gameboard.interactive:
            self.confirm_end_turn()

    def confirm_end_turn(self):
        popup = Toplevel(self.Gameboard.root, background="khaki")
        popup.title("End turn")
        popup.transient(self.Gameboard.root)

        def end_turn():
            popup.destroy()
            self.Gameboard.interactive = False
            self.Gameboard.send({"action": "info_button", "name": self.name})

        Label(popup, text="Are you sure you want to end your turn?", background="khaki", font=("Arial", 14)).grid(row=0, column=0, columnspan=2, padx=30, pady=20)
        Button(popup, text="End turn", command=end_turn, font=("Arial", 12)).grid(row=1, column=0, padx=20, pady=(0, 20))
        Button(popup, text="Cancel", command=popup.destroy, font=("Arial", 12)).grid(row=1, column=1, padx=20, pady=(0, 20))
        popup.wait_visibility()
        popup.grab_set()  # nothing else can be clicked until this is answered
            
