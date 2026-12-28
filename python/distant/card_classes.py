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

    def all_keywords(self):
        return self.keywords

    def has_legal_target(self):
        """False if this card needs a target and there is none: it can't be played then.
        Players can always be played, even if their Entrance effect has no target."""
        return True

    def add_to_game(self, Game):
        self.Game = Game
        self.shown_cost = None  # what its owner sees in their hand, once it has been there
        
    def add_to_place(self, place):
        if place in self.Game.list_graphic_places:
            self.Game.add_card_gameboard(self, place)
        self.place = place
        self.number = len(place.cards)
        place.cards.append(self)
        self.Game.place_changed(place)
        
    def remove_from_place(self):
        if self.place in self.Game.list_graphic_places:
            self.Game.remove_card_gameboard(self)
        if self.place != None:
            self.place.cards.remove(self)
            # Keep numbers equal to list indices, as the clients do on their side.
            for i, card in enumerate(self.place.cards):
                card.number = i
            self.Game.place_changed(self.place)
        self.place = None
        self.number = -999
        
    def move_to(self, new_place, origin=None):
        """origin: the card it is seen leaving from, if it is in no place (the wearer of a gear)."""
        self.Game.send_flight(self, self if self.place != None else origin, new_place)
        self.remove_from_place()
        self.add_to_place(new_place)
        
    def change_position(self, new_position):
        self.position = new_position
        if self.place in self.Game.list_graphic_places:
            self.Game.send_card_update(self, {"action": "change_position", "new_position": new_position})
        
    def once_card_played(self, change_thinking=True):
        friendly_field = self.Game.dict_players_places[self.owner]["Friendly Field"]
        if change_thinking:
            reduction = len([friendly_field[i] for i in range(len(friendly_field)) if key.reduce_gear_cost in friendly_field[i].all_keywords()]) if self.type == typecard.gear else 0
            real_cost = max(self.cost - reduction, 0)
            self.Game.thinking[self.owner][0] -= real_cost
            self.Game.send_thinking(self.owner)
        if hasattr(self, "effect"):
            self.effect(step.entrance, self)
        step_played = step.player_played if self.type == typecard.player else (step.tactic_played if self.type == typecard.tactic else step.gear_played)
        for card in friendly_field:
            card.effect(step_played, card)
        if change_thinking:
            self.Game.n_cards_played_this_turn += 1
        print(f"{self.name} has been played")
                
    def display_data(self):
        """Everything a client needs to draw this card as it is now (current stats, cost...)."""
        data = {"ID": self.ID, "name": self.name, "rare": self.rare, "cost": self.cost,
                "descript": self.descript, "type": self.type, "position": self.position}
        if hasattr(self, "attack"):
            data["attack"] = self.attack
            data["defense"] = self.defense
            data["base_attack"] = self.base_attack
            data["base_defense"] = self.base_defense
        return data

    def flying_data(self):
        """What a client needs to draw the simplified card of an animation."""
        return {"name": self.name, "ID": self.ID, "rare": self.rare}

    def list_data(self):
        """display_data, and the number in the place, for the windows listing the cards of a place."""
        return {**self.display_data(), "number": self.number}

    def change_cost(self, new_cost):
        self.cost = new_cost
        if self.place in self.Game.list_graphic_places:
            self.Game.send_card_update(self, {"action": "change_cost", "new_cost": new_cost})

    def display_card(self):
        return DisplayCard(self.ID, self.name, self.rare, self.cost, self.descript, self.type, self.position)

class Player(Card):
    def __init__(self, Identity, Name, Rarity, Cost, ATK, DEF, Description, Effect, Keywords, Position=pos.none):
        super().__init__(Identity, Name, Rarity, Cost, Description, Keywords, Position)
        self.card_effect = Effect
        self.attack = ATK
        self.defense = DEF
        self.init_attack = ATK
        self.init_defense = DEF
        self.base_attack = ATK  # printed stats: never change, unlike init_attack/init_defense
        self.base_defense = DEF
        self.init_cost = Cost
        self.tired = True
        self.has_attacked = False  # since it last woke up
        self.gear = None
        self.type = typecard.player
        
    def __str__(self):
        return f"({self.cost}) {self.name}: {self.attack}/{self.defense}"
    
    def display_card(self):
        return DisplayPlayerGear(self.ID, self.name, self.rare, self.cost, self.attack, self.defense, self.descript, self.type, self.position)
    
    def all_keywords(self):
        return self.keywords + self.gear.keywords if self.gear != None else self.keywords
    
    def effect(self, step_given, itself):
        """Give a step to the effect of the card and its keywords. The card glows if they do something."""
        self.Game.running_effects.append([self, False])
        try:
            self.card_effect(step_given, itself)
        finally:
            self.Game.running_effects.pop()

    def wake_up(self):
        """Let this player attack or change position (again)."""
        self.tired = False
        self.has_attacked = False

    def combat(self, opponent):
        self.tired = True
        self.has_attacked = True
        to_remove = []
        self.Game.send_cards_event("combat", [self, opponent])
        # Damage is simultaneous: both amounts come from the stats before the fight,
        # and each only lowers the position stat of the other player.
        damage_to_opponent = self.get_position_stat()
        damage_to_self = opponent.get_position_stat() if not (key.distance in self.all_keywords()) else 0
        if damage_to_self > 0:
            self.give_position_stat(-damage_to_self)
        if damage_to_opponent > 0:
            opponent.give_position_stat(-damage_to_opponent)
        if opponent.should_die():
            to_remove.append(opponent)
        else:
            opponent.effect(step.defended, opponent)
        if self.should_die():
            to_remove.append(self)
        else:
            self.effect(step.attacked, self)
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
            to_bench_place, to_bench_number = self.Game.ask_for_target(self.owner, ["Friendly Field"], forced, message=f"Your field is full (5 players): choose which one goes to the bench to make room for {self.name}", card=self)
            if to_bench_place == "Friendly Field":
                target_field[to_bench_number].move_to(target_bench)
                self.move_to(target_field)
            else:
                if from_hand:
                    self.change_position(pos.none)
                    self.Game.send(self.owner, {"action": "deactivate", "place": self.Game.place_mapping[self.place][self.owner], "number": self.number})
        if self.place == target_field:
            self.Game.announce(self)
            if (key.speed in self.all_keywords()) and (not self.Game.last_chance):
                self.wake_up()
                self.Game.send(self.owner, {"action": "activate", "place": self.Game.place_mapping[self.place][self.owner], "number": self.number})
            self.change_position(position)
            if self.tired:
                # The buttons were enabled to choose the position; it can't attack this turn
                self.Game.send(self.owner, {"action": "deactivate", "place": self.Game.place_mapping[self.place][self.owner], "number": self.number})
            self.once_card_played(change_thinking=(from_hand & (not self.Game.last_chance)))
    
    def give_stats(self, ATK, DEF):
        # Stats never go below 0; only the change actually applied counts
        ATK = max(self.attack + ATK, 0) - self.attack
        DEF = max(self.defense + DEF, 0) - self.defense
        self.attack += ATK
        self.defense += DEF
        if self.place in self.Game.list_graphic_places and (ATK != 0 or DEF != 0):
            self.Game.send_card_update(self, {"action": "give_stats", "attack": ATK, "defense": DEF})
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
        self.has_attacked = False
        self.position = pos.none
        self.attack = self.init_attack
        self.defense = self.init_defense
        self.cost = self.init_cost
        
    def add_gear(self, gear):
        self.gear = gear
        self.give_stats(gear.attack, gear.defense)
        self.Game.send_card_update(self, {"action": "gear_equipped"})
        self.descript += "\nGEAR: " + gear.descript
        self.Game.send_card_update(self, {"action": "new_description", "description": self.descript})

    def remove_gear(self, change_stats=True):
        if not self.gear == None:
            self.descript = self.init_descript
            self.Game.send_card_update(self, {"action": "new_description", "description": self.descript})
            gear, self.gear = self.gear, None  # detached first: it must not react to its own removal
            if change_stats:
                self.give_stats(-gear.attack, -gear.defense)

class Gear(Card):
    def __init__(self, Identity, Name, Rarity, Cost, ATK, DEF, Description, Keywords, Position=pos.none):
        super().__init__(Identity, Name, Rarity, Cost, Description, Keywords, Position)
        self.attack = ATK
        self.defense = DEF
        self.init_attack = ATK
        self.init_defense = DEF
        self.base_attack = ATK  # printed stats: never change, unlike init_attack/init_defense
        self.base_defense = DEF
        self.init_cost = Cost
        self.tired = True
        self.gear = None
        self.type = typecard.gear
        
    def __str__(self):
        return f"({self.cost}) {self.name}: {self.attack}/{self.defense}"

    def has_legal_target(self):
        return any(card.gear == None for card in self.Game.dict_players_places[self.owner]["Friendly Field"])

    def play_effect(self, position=pos.none, forced=False):
        target_field = self.Game.dict_players_places[self.owner]["Friendly Field"]
        from_hand = (self.place == self.Game.dict_players_places[self.owner]["Friendly Hand"])
        if len([target_field.cards[i] for i in range(len(target_field.cards)) if target_field.cards[i].gear == None]) > 0:
            self.change_position(pos.highlighted)
            gear_target_place, gear_target_number = self.Game.ask_for_target(self.owner, ["Friendly Field"], forced, message=f"Choose which of your players wears {self.name} ({self.attack:+d};{self.defense:+d})", valid=lambda card: card.gear == None, card=self)
            self.change_position(pos.none)
            if gear_target_place == "Friendly Field":
                gear_target = target_field[gear_target_number]
                self.Game.announce(self, on=gear_target)
                self.Game.send_flight(self, self, gear_target)
                self.remove_from_place()
                gear_target.add_gear(self)
                self.once_card_played(change_thinking=(from_hand & (not self.Game.last_chance)))
        else:
            if forced:
                self.Game.announce(self)
                self.remove_from_place()
                self.once_card_played(change_thinking=(from_hand & (not self.Game.last_chance)))

    def display_card(self):
        return DisplayPlayerGear(self.ID, self.name, self.rare, self.cost, self.attack, self.defense, self.descript, self.type, self.position)
    
class Tactic(Card):
    def __init__(self, Identity, Name, Rarity, Cost, Description, Effect, Keywords, Position=pos.none, legal_target=None):
        """legal_target(itself): whether there is something to target, for tactics that need it."""
        super().__init__(Identity, Name, Rarity, Cost, Description, Keywords, Position)
        self.legal_target = legal_target
        self.effect = Effect
        self.init_effect = Effect
        self.init_cost = Cost
        self.tired = True
        self.type = typecard.tactic
        
    def __str__(self):
        return f"({self.cost}) {self.name}"
    
    def has_legal_target(self):
        return self.legal_target is None or self.legal_target(self)

    def play_effect(self, position=pos.none, forced=False):
        from_hand = (self.place == self.Game.dict_players_places[self.owner]["Friendly Hand"])
        self.Game.send_flight(self, self, LAST_TACTIC)
        self.remove_from_place()
        self.position = pos.none  # it was highlighted if chosen as a Last chance card
        for player in ("Player 1", "Player 2"):
            self.Game.send(player, {"action": "tactic_played", "player": self.owner, "card": self.display_data()})
        self.Game.announce(self)
        self.once_card_played(change_thinking=(from_hand & (not self.Game.last_chance)))
    
    def display_card(self):
        return DisplayCard(self.ID, self.name, self.rare, self.cost, self.descript, self.type, self.position)