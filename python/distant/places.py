import random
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
            self.Game.send(self.owner, {"action": "show_button", "place": name_to_send, "list": [card.list_data() for card in cards], "have_to_select": True, "select_for": for_card_name})

    def pick_cards(self, for_card_name, n_max, cards=None):
        """Up to n_max different cards of this place, among `cards` if given (default: all).

        The owner picks them one by one during their turn, else they are random. They are all
        picked before any is played, so a card coming back here meanwhile can't be picked again."""
        remaining = list(self) if cards is None else list(cards)
        n_cards = min(n_max, len(remaining))
        if self.Game.active_player != self.owner:
            return random.sample(remaining, n_cards)
        picked = []
        for n in range(n_cards):
            self.ask_play_from_here(for_card_name, remaining)
            self.Game.send(self.owner, {"action": "message", "text": f"{for_card_name}: choose card {n + 1} of {n_cards} in the window, then click OK. They are played in this order once all are chosen"})
            card = self[self.Game.wait_for_card_choice(for_card_name)]
            if card not in remaining:
                # Not in the list shown: take another copy, or any card left
                card = next((other for other in remaining if other.name == card.name), remaining[0])
            remaining.remove(card)
            picked.append(card)
        return picked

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