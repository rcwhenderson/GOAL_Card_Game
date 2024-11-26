import numpy as np
from tkinter import *
from tkinter import ttk
from tools import *
from display_card_classes import DisplayCard, DisplayPlayerGear

class Card:
    def __init__(self, Identity, Name, Rarity, Cost, Description, Keywords, Position=pos.none):
        self.ID = Identity
        self.name = Name
        self.rare = Rarity
        self.cost = Cost
        self.init_cost = Cost
        self.descript = Description
        self.init_descript = Description
        self.position = Position
        self.graphic = None
        self.number = -999
        self.place = ""
        self.holder_number = -999
        self.keywords = Keywords
        self.init_keywords = Keywords
        self.owner = None

    def __str__(self):
        return f"({self.cost}) {self.name}"
    
    def display_card(self):
        return DisplayCard(self.ID, self.name, self.rare, self.cost, self.descript, self.position)

class Player(Card):
    def __init__(self, Identity, Name, Rarity, Cost, ATK, DEF, Description, Effect, Keywords, Position=pos.none):
        super().__init__(Identity, Name, Rarity, Cost, Description, Keywords, Position)
        self.effect = Effect
        self.init_effect = Effect
        self.attack = ATK
        self.defense = DEF
        self.init_attack = ATK
        self.init_defense = DEF
        self.init_cost = Cost
        self.tired = True
        self.gear = None
        self.type = type.player
        
    def __str__(self):
        return f"({self.cost}) {self.name}: {self.attack}/{self.defense}"
    
    def display_card(self):
        return DisplayPlayerGear(self.ID, self.name, self.rare, self.cost, self.attack, self.defense, self.descript, self.type, self.position)
    
class Gear(Card):
    def __init__(self, Identity, Name, Rarity, Cost, ATK, DEF, Description, Keywords, Position=pos.none):
        super().__init__(Identity, Name, Rarity, Cost, Description, Keywords, Position)
        self.attack = ATK
        self.defense = DEF
        self.init_attack = ATK
        self.init_defense = DEF
        self.init_cost = Cost
        self.tired = True
        self.gear = None
        self.type = type.player
        
    def __str__(self):
        return f"({self.cost}) {self.name}: {self.attack}/{self.defense}"

    def display_card(self):
        return DisplayPlayerGear(self.ID, self.name, self.rare, self.cost, self.attack, self.defense, self.descript, self.type, self.position)
    
class Tactic(Card):
    def __init__(self, Identity, Name, Rarity, Cost, Description, Effect, Keywords, Position=pos.none):
        super().__init__(Identity, Name, Rarity, Cost, Description, Keywords, Position)
        self.effect = Effect
        self.init_effect = Effect
        self.init_cost = Cost
        self.tired = True
        self.type = type.tactic
        
    def __str__(self):
        return f"({self.cost}) {self.name}"
    
    def display_card(self):
        return DisplayCard(self.ID, self.name, self.rare, self.cost, self.descript, self.type, self.position)