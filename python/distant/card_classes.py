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
        self.place = None
        self.holder_number = -999
        self.keywords = Keywords
        self.init_keywords = Keywords
        self.owner = None
        self.type = None

    def add_to_game(self, Game):
        self.Game = Game
        
    def add_to_place(self, place):
        self.place = place
        place.cards.append(self)
        if place in self.Game.list_graphic_places:
            self.Game.add_card_gameboard(self.name, place)
        
    def remove_from_place(self):
        if self.place != None:
            self.place.cards.remove(self)
        self.place = None
        if self.place in self.Game.list_graphic_places:
            self.Game.remove_card_gameboard(self)
        
    def move_to(self, new_place):
        self.remove_from_place()
        self.add_to_place(new_place)
        if self.place in self.Game.list_graphic_places:
            if new_place in self.Game.list_graphic_places:
                self.Game.move_card_gameboard(self, new_place)
            else:
                self.Game.remove_card_gameboard(self)
        else:
            if new_place in self.Game.list_graphic_places:
                self.Game.add_card_gameboard(self.name, new_place)
            

    def __str__(self):
        return f"({self.cost}) {self.name}"
    
    def display_card(self):
        return DisplayCard(self.ID, self.name, self.rare, self.cost, self.descript, self.type, self.position)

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