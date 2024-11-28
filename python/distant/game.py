import time
import json
from places import Place
from define_cards import dict_fantasy, dict_futuristic, dict_historical, dict_monstrous, dict_wildlife
dict_all = {**dict_fantasy, **dict_futuristic, **dict_historical, **dict_monstrous, **dict_wildlife}

class GOALGame:
    def __init__(self):
        self.ready = 0
        self.holder = []
        self.create_places()

    def add_card_in_holder(self, card, owner):
        card.owner = owner
        self.holder.append(card)
        card.add_to_game(self)
        card.holder_number = len(self.holder) - 1

    def create_places(self):
        self.P1_Field = Place("P1 Field")
        self.P2_Field = Place("P2 Field")
        self.P1_Hand = Place("P1 Hand")
        self.P2_Hand = Place("P2 Hand")
        self.P1_Bench = Place("P1 Bench")
        self.P2_Bench = Place("P2 Bench")
        self.P1_Hospital = Place("P1 Hospital")
        self.P2_Hospital = Place("P2 Hospital")
        self.P1_Deck = Place("P1 Deck")
        self.P2_Deck = Place("P2 Deck")
        self.P1_Exile = Place("P1 Exile")
        self.P2_Exile = Place("P2 Exile")
        self.list_graphic_places = [self.P1_Field, self.P2_Field, self.P1_Hand, self.P2_Hand]

    def send(self, player, instructions):
        self.dict_queues[self.dict_addr[player]].put(json.dumps(instructions))

    def start_game(self, dict_addr, dict_queues):
        self.dict_addr = dict_addr
        self.dict_queues = dict_queues
        self.active_player = "Player 1"
        self.send(self.active_player, {"action": "interact"})

    def add_card_gameboard(self, card_name, place):
        dict_places = self.get_gameboard_places_from_game_places(place)
        for player in dict_places.keys():
            if not dict_places[player] == "Opposing Hand":
                self.send(player, {"action": "create", "card_name": card_name, "place": dict_places[player]})

    def remove_card_gameboard(self, card):
        current_place = card.place
        dict_places = self.get_gameboard_places_from_game_places(current_place)
        for player in dict_places.keys():
            if not dict_places[player] == "Opposing Hand":
                self.send(player, {"action": "move", "current_place": dict_places[player], "number": card.number, "new_place": "Friendly Exile"})

    def move_card_gameboard(self, card, new_place):
        current_place = card.place
        number = card.number
        dict_places = self.get_gameboard_places_from_game_places(current_place)
        dict_new_places = self.get_gameboard_places_from_game_places(new_place)
        for player in dict_places.keys():
            if not dict_places[player] == "Opposing Hand":
                if not dict_new_places[player] == "Opposing Hand":
                    self.send(player, {"action": "move", "current_place": dict_places[player], "number": number, "new_place": dict_new_places[player]})
                else:
                    self.remove_card_gameboard(current_place, number)
            else:
                if not dict_new_places[player] == "Opposing Hand":
                    self.add_card_gameboard(current_place[number].name, new_place)

    def get_gameboard_places_from_game_places(self, place):
        if place == self.P1_Field:
            return {"Player 1": "Friendly Field", "Player 2": "Opposing Field"}
        if place == self.P2_Field:
            return {"Player 1": "Opposing Field", "Player 2": "Friendly Field"}
        if place == self.P1_Hand:
            return {"Player 1": "Friendly Hand", "Player 2": "Opposing Hand"}
        if place == self.P2_Hand:
            return {"Player 1": "Opposing Hand", "Player 2": "Friendly Hand"}

    def act_on(self, instruction, player):
        if instruction["action"] == "info_button":
            field = self.P1_Field if player == "Player 1" else self.P2_Field
            card = dict_all["Ant"]()
            self.add_card_in_holder(card, player)
            card.add_to_place(field)
        return