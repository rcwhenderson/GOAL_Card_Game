import numpy as np
from tools import step

class Place:
    def __init__(self, Game, name, owner):
        self.name = name
        self.cards = []
        self.owner = owner
        self.Game = Game

    def __str__(self):
        return self.name

    def __len__(self):
        return len(self.cards)
    
    def __iter__(self):
        return self.cards.__iter__()
    
    def __getitem__(self, key):
        return self.cards[key]
    
    def exile(self, have_to_select=True):
        if len(self) > 0:
            name_for_owner = self.Game.place_mapping[self][self.owner]  # e.g. "Friendly Hand"
            target_place, target_number = self.Game.ask_for_target(self.owner, [name_for_owner], have_to_select)
            if target_place == name_for_owner:
                self[target_number].move_to(self.Game.dict_players_places[self.owner]["Friendly Exile"])
                for card_field in self.Game.dict_players_places[self.owner]["Friendly Field"]:
                    card_field.effect(step.exile, card_field)
                    
    def ask_play_from_here(self, for_card_name, cards=None):
        """Ask the owner to pick a card of this place, among `cards` if given (default: all)."""
        name_to_send = self.Game.place_mapping[self][self.owner]
        cards = list(self) if cards is None else cards
        if len(cards) > 0:
            self.Game.send(self.owner, {"action": "message", "text": f"{for_card_name}: choose a card in the window that just opened, then click OK"})
            self.Game.send(self.owner, {"action": "show_button", "place": name_to_send, "list": [card.name for card in cards], "have_to_select": True, "select_for": for_card_name})

class Deck(Place):
    def __init__(self, Game, name, owner, cards):
        super().__init__(Game, name, owner)
        self.cards = cards
        
    def shuffle(self):
        np.random.shuffle(self.cards)
        for i, card in enumerate(self):
            card.number = i
            
    def draw(self, card_to_draw=None):
        if len(self) > 0:
            if card_to_draw == None:
                card = self[0]
            else:
                card = card_to_draw
            print("Player {} draws {}".format(self.owner, card.name))
            if self.Game.round > 0:  # not for the starting hand and the mulligan
                self.Game.send(self.owner, {"action": "draw"})
            target_hand = self.Game.dict_players_places[self.owner]["Friendly Hand"]
            target_field = self.Game.dict_players_places[self.owner]["Friendly Field"]
            target_exiled = self.Game.dict_players_places[self.owner]["Friendly Exile"]
            if len(target_hand) < 7:
                card.move_to(target_hand)
                for card_field in target_field:
                    card_field.effect(step.draw, card_field)
            else:
                card.move_to(target_exiled)
                for card_field in target_field:
                    card_field.effect(step.exile, card_field)    