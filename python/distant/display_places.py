from tkinter import *
from tkinter import ttk
import numpy as np
import json

def get_curr_screen_geometry():
    rootgeo = Tk()
    rootgeo.update_idletasks()
    rootgeo.attributes('-fullscreen', True)
    rootgeo.state('iconic')
    geometry = rootgeo.winfo_geometry()
    rootgeo.destroy()
    width, height, x_offset, y_offset = map(int, geometry.replace('x', '+').split('+'))
    return width, height, x_offset, y_offset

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
    
    def show(self, list_cards):
        print(f"Button clicked: {self.name}")
        
    def action(self):
        data = {"action": "show_button", "name": self.name}
        self.Gameboard.send(data)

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
        self.display_thinking.set("{}/{}".format(0, 0))
        self.display_turn = StringVar()
        self.player_abrev = "P1"  if self.Gameboard.player == "Player 1" else "P2"
        self.display_turn.set("T{} {} (1st)".format(0, self.player_abrev))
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
        friendly_thinkink = Label(self.graphic, textvariable=self.display_thinking, background=self.background, foreground="darkblue", font=("Arial", 12, "bold"))
        friendly_thinkink.grid(column=0, row=3)
        turn_number = Label(self.graphic, textvariable=self.display_turn, background=self.background, foreground="darkblue", font=("Arial", 12, "bold"))
        turn_number.grid(column=1, row=3)
        
    def action(self):
        if self.Gameboard.interactable:
            self.Gameboard.interactable = False
            data = {"action": "info_button", "name": self.name}
            self.Gameboard.send(data)
