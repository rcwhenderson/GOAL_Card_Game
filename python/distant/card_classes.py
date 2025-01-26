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

    def __str__(self):
        return f"({self.cost}) {self.name}"

    def add_to_game(self, Game):
        self.Game = Game
        
    def add_to_place(self, place):
        if place in self.Game.list_graphic_places:
            self.Game.add_card_gameboard(self.name, place)
        self.place = place
        place.cards.append(self)
        
    def remove_from_place(self):
        if self.place in self.Game.list_graphic_places:
            self.Game.remove_card_gameboard(self)
        if self.place != None:
            self.place.cards.remove(self)
        self.place = None
        
    def move_to(self, new_place):
        if self.place in self.Game.list_graphic_places:
            if new_place in self.Game.list_graphic_places:
                self.Game.move_card_gameboard(self, new_place)
            else:
                self.Game.remove_card_gameboard(self)
        else:
            if new_place in self.Game.list_graphic_places:
                self.Game.add_card_gameboard(self.name, new_place)
        self.remove_from_place()
        self.add_to_place(new_place)
        
    def change_position(self, new_position):
        self.position = new_position
        if self.place in self.Game.list_graphic_places:
            self.Game.send({"action": "change_position", "place": self.place.name, "number": self.number, "new_position": new_position})
        
    def once_card_played(self, change_thinking=True):
        friendly_field = self.Game.dict_players_places[self.owner]["Friendly Field"]
        if change_thinking:
            reduction = len([friendly_field[i] for i in range(len(friendly_field)) if key.reduce_gear_cost in friendly_field[i].all_keywords()]) if self.type == typecard.gear else 0
            real_cost = max(self.cost - reduction, 0)
            self.Game.thinking[self.owner][0] -= real_cost
            self.Game.send(self.owner, {"action": "update_thinking", "thinking": self.Game.thinking[self.owner]})
        try:
            self.effect(step.entrance, self)
        except AttributeError:
            pass
        step_played = step.player_played if self.type == typecard.player else (step.tactic_played if self.type == typecard.tactic else step.gear_played)
        for card in friendly_field:
            card.effect(step_played, card)
        if change_thinking:
            self.Game.n_cards_played_this_turn += 1
        print(f"{self.name} has been played")
                
    def change_cost(self, new_cost):
        self.cost = new_cost
        if self.place in self.Game.list_graphic_places:
            self.Game.send({"action": "change_cost", "place": self.place.name, "number": self.number, "new_cost": new_cost})
    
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
        self.type = typecard.player
        
    def __str__(self):
        return f"({self.cost}) {self.name}: {self.attack}/{self.defense}"
    
    def display_card(self):
        return DisplayPlayerGear(self.ID, self.name, self.rare, self.cost, self.attack, self.defense, self.descript, self.type, self.position)
    
    def all_keywords(self):
        return self.keywords + self.gear.keywords if self.gear != None else self.keywords
    
    def combat(self, opponent):
        self.tired = True
        to_remove = []
        self_damage = opponent.get_position_stat() if not (key.distance in self.all_keywords()) else 0
        self.give_position_stat(-self_damage)
        opponent.give_position_stat(-self.get_position_stat())
        if opponent.should_die():
            to_remove.append(opponent)
        else:
            opponent.effect(step.defended, opponent)
        if self.should_die():
            to_remove.append(self)
        else:
            self.effect(step.attacked, self, self.Game)
        self.Game.injure_step(to_remove)

    def get_position_stat(self):
        return self.attack if self.position == pos.attack else self.defense
    
    def get_non_position_stat(self):
        return self.attack if self.position == pos.defense else self.defense
    
    def play_effect(self, position, forced=False):
        from_hand = (self.place == self.Game.dict_players_places[self.owner]["Friendly Hand"])
        if from_hand:
            self.change_position(pos.highlighted)
        target_field = self.Game.dict_players_places[self.owner]["Friendly Field"]
        target_bench = self.Game.dict_players_places[self.owner]["Friendly Bench"]
        if len(target_field) < 5:
            self.move_to(target_field)
        else:
            to_bench_place, to_bench_number = self.Game.ask_for_target(self.owner, ["Friendly Field"], forced)
            if to_bench_place == "Friendly Field":
                target_field[to_bench_number].move_to(target_bench)
                self.move_to(target_field)
            else:
                if from_hand:
                    self.change_position(pos.none)
                    self.Game.send({"action": "deactivate", "place": self.place.name, "number": self.number})
        if self.place == target_field:
            if (key.speed in self.all_keywords()) and (not self.game.last_chance):
                self.tired = False
                self.Game.send({"action": "activate", "place": self.place.name, "number": self.number})
            self.change_position(position)
            self.once_card_played(change_thinking=(from_hand & (not self.Game.last_chance)))
    
    def give_stats(self, ATK, DEF):
        self.attack += ATK
        self.defense += DEF
        if self.place in self.Game.list_graphic_places:
            self.Game.send({"action": "give_stats", "place": self.place.name, "number": self.number, "attack": ATK, "defense": DEF})
        if ATK + DEF < 0:
            self.effect(step.lost_stat, self)
        if ATK + DEF > 0:
            self.effect(step.gained_stat, self)
        
    def give_position_stat(self, stat):
        self.give_stats(stat, 0) if self.position == pos.attack else self.give_stats(0, stat)
    
    def should_die(self):
        return self.get_position_stat() <= 0
    
    def reset(self):
        self.tired = True
        self.position = pos.none
        self.attack = self.init_attack
        self.defense = self.init_defense
        self.cost = self.init_cost
        
    def add_gear(self, gear):
        self.gear = gear
        self.give_stats(gear.attack, gear.defense)
        self.descript += "\nGEAR: " + gear.descript
        self.Game.send({"action": "new_description", "place": self.place.name, "number": self.number, "description": self.descript})
        
    def remove_gear(self, change_stats=True):
        if not self.gear == None:
            self.descript = self.init_descript
            self.Game.send({"action": "new_description", "place": self.place.name, "number": self.number, "description": self.descript})
            if change_stats:
                self.give_stats(-self.gear.attack, -self.gear.defense)
            self.gear = None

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
        self.type = typecard.player
        
    def __str__(self):
        return f"({self.cost}) {self.name}: {self.attack}/{self.defense}"

    def play_effect(self, position=pos.none, forced=False):
        target_field = self.Game.dict_players_places[self.owner]["Friendly Field"]
        from_hand = (self.place == self.Game.dict_players_places[self.owner]["Friendly Hand"])
        if len([target_field.cards[i] for i in range(len(target_field.cards)) if target_field.cards[i].gear == None]) > 0:
            self.change_position(pos.highlighted)
            gear_target_place, gear_target_number = self.Game.ask_for_target(self.owner, ["Friendly Field"], forced)
            self.change_position(pos.none)
            if gear_target_place == "Friendly Field" and target_field[gear_target_number].gear == None:
                gear_target = target_field[gear_target_number]
                self.remove_from_place()
                gear_target.add_gear(self)
                self.once_card_played(change_thinking=(from_hand & (not self.Game.last_chance)))
            elif forced:
                self.remove_from_place()
                self.once_card_played(change_thinking=(from_hand & (not self.Game.last_chance)))
        else:
            if forced:
                self.remove_from_place()
                self.once_card_played(change_thinking=(from_hand & (not self.Game.last_chance)))

    def display_card(self):
        return DisplayPlayerGear(self.ID, self.name, self.rare, self.cost, self.attack, self.defense, self.descript, self.type, self.position)
    
class Tactic(Card):
    def __init__(self, Identity, Name, Rarity, Cost, Description, Effect, Keywords, Position=pos.none):
        super().__init__(Identity, Name, Rarity, Cost, Description, Keywords, Position)
        self.effect = Effect
        self.init_effect = Effect
        self.init_cost = Cost
        self.tired = True
        self.type = typecard.tactic
        
    def __str__(self):
        return f"({self.cost}) {self.name}"
    
    def play_effect(self, position=pos.none, forced=False):
        from_hand = (self.place == self.Game.dict_players_places[self.owner]["Friendly Hand"])
        self.remove_from_place()
        self.once_card_played(change_thinking=(from_hand & (not self.Game.last_chance)))
    
    def display_card(self):
        return DisplayCard(self.ID, self.name, self.rare, self.cost, self.descript, self.type, self.position)