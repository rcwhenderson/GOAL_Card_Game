import numpy as np
from tkinter import *
from tkinter import ttk
from tools import *

class DisplayCard():
    def __init__(self, Identity, Name, Rarity, Cost, Description, Type, Position=pos.none):
        self.ID = Identity
        self.name = Name
        self.rare = Rarity
        self.cost = IntVar()
        self.cost.set(Cost)
        self.descript = Description
        self.position = Position
        self.graphic = None
        self.number = -999
        self.place = ""
        self.type = Type
        
    def __str__(self):
        return f"({self.cost}) {self.name}"

    def tkinter_display_base(self, frame):
        self.display_cost = IntVar()
        self.display_cost.set(self.cost)
        self.graphic = Frame(frame, bg=dict_pos_color[self.position], width=self.game.card_width, height=self.game.card_height)
        background_inner = dict_ID_color[self.ID]
        self.graphic.grid_propagate(False)
        self.graphic.grid_rowconfigure(0, weight=1)
        self.graphic.grid_columnconfigure(0, weight=1)
        self.inner_card = Frame(self.graphic, background=background_inner)
        self.inner_card.grid_rowconfigure(2, weight=1)
        self.inner_card.grid_columnconfigure(0, weight=5)
        self.inner_card.grid_columnconfigure(1, weight=1)
        self.inner_card.grid(column=0, row=0, padx=10, pady=10, sticky=(N, S, E, W))
        self.inner_card.bind("<Button-1>", lambda e: self.action_effect())
        self.name_wdg = Label(self.inner_card, text=self.name, background=dict_ID_color[self.ID], font=("Arial", 9, "bold"), foreground=dict_rare_color[self.rare])
        self.name_wdg.grid(column=0, row=0, sticky=(W))
        self.name_wdg.bind("<Button-1>", lambda e: self.action_effect())
        self.cost_wdg = Label(self.inner_card, textvariable=self.cost, background=dict_ID_color[self.ID], font=("Arial", 10), foreground="darkblue")
        self.cost_wdg.grid(column=1, row=0, sticky=(E))
        self.cost_wdg.bind("<Button-1>", lambda e: self.action_effect())
        self.type_wdg = Label(self.inner_card, text=self.type, background=dict_ID_color[self.ID], font=("Arial", 8, "bold"), anchor="center", foreground=dict_type_color[self.type])
        self.type_wdg.grid(column=0, row=1, columnspan=2)
        self.type_wdg.bind("<Button-1>", lambda e: self.action_effect())
        self.description_wdg = Text(self.inner_card, background=dict_ID_color[self.ID], height=80, width=80, wrap="word", font=("Arial", 10))
        self.description_wdg.insert(1.0, self.descript)
        apply_bold_to_all_words(self.description_wdg)
        self.description_wdg['state'] = 'disabled'
        self.description_wdg.grid(column=0, row=2, columnspan=2)
        self.description_wdg.bind("<Button-1>", lambda e: self.action_effect())
        return self.graphic
    
    def tkinter_display(self, frame):
        self.tkinter_display_base(frame)
        
    def change_description(self, new_description):
        self.descript = new_description
        self.description_wdg['state'] = 'normal'
        self.description_wdg.delete(1.0, END)
        self.description_wdg.insert(1.0, self.descript)
        apply_bold_to_all_words(self.description_wdg)
        self.description_wdg['state'] = 'disabled'
        
    def change_cost(self, new_cost):
        self.cost.set(new_cost)

class DisplayPlayerGear(DisplayCard):
    def __init__(self, Identity, Name, Rarity, Cost, ATK, DEF, Description, Type, Position=pos.none):
        super().__init__(Identity, Name, Rarity, Cost, Description, Type, Position)
        self.attack = IntVar()
        self.attack.set(ATK)
        self.defense = IntVar()
        self.defense.set(DEF)
        
    def __str__(self):
        return f"({self.cost}) {self.name}: {self.attack}/{self.defense}"

    def tkinter_display(self, frame):
        self.tkinter_display_base(frame)
        play_frame = ttk.Frame(self.inner_card)
        play_frame.grid(column=0, row=3, columnspan=2, sticky=(N, S, E, W))
        play_frame.grid_rowconfigure(0, weight=1)
        play_frame.grid_columnconfigure(0, weight=1)
        play_frame.grid_columnconfigure(1, weight=1)
        self.attack_button = ttk.Button(play_frame, textvariable=self.attack, style="Attack.TButton", command=self.attack_effect)
        self.attack_button.grid(column=0, row=0, sticky=(N, S, E, W))
        if (self.tired or self.position == pos.defense):
            self.attack_button.state(["disabled"])
        self.defense_button = ttk.Button(play_frame, textvariable=self.defense, style="Defense.TButton", command=self.defense_effect)
        self.defense_button.grid(column=1, row=0, sticky=(N, S, E, W))
        if (self.tired or self.position == pos.attack):
            self.defense_button.state(["disabled"])
            
        def change_stats(self, new_attack, new_defense):
            self.attack.set(new_attack)
            self.defense.set(new_defense)
            
        def give_stats(self, attack, defense):
            change_stats(self.attack.get() + attack, self.defense.get() + defense)