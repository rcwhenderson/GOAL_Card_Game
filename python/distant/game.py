import time
import json
import random
from places import Place, Deck
import numpy as np
from tools import step, pos, key, typecard
from define_cards import dict_fantasy, dict_futuristic, dict_historical, dict_monstrous, dict_wildlife
dict_all = {**dict_fantasy, **dict_futuristic, **dict_historical, **dict_monstrous, **dict_wildlife}

class GOALGame:
    def __init__(self):
        self.ready = 0
        self.holder = []
        self.targets = np.array([["", 0]] * 100000, dtype=object)
        self.dict_card_choices = {"Lord Demonos": [], "Actually Fine": [], "Sketchy Miracle": [], "Rise of The Deads": []}
        self.create_places()

    def add_card_in_holder(self, card, owner):
        card.owner = owner
        self.holder.append(card)
        card.add_to_game(self)
        card.holder_number = len(self.holder) - 1

    def create_places(self):
        self.P1_Field = Place(self, "P1 Field", "Player 1")
        self.P2_Field = Place(self, "P2 Field", "Player 2")
        self.P1_Hand = Place(self, "P1 Hand", "Player 1")
        self.P2_Hand = Place(self, "P2 Hand", "Player 2")
        self.P1_Bench = Place(self, "P1 Bench", "Player 1")
        self.P2_Bench = Place(self, "P2 Bench", "Player 2")
        self.P1_Hospital = Place(self, "P1 Hospital", "Player 1")
        self.P2_Hospital = Place(self, "P2 Hospital", "Player 2")
        self.P1_Deck = Deck(self, "P1 Deck", "Player 1", [])
        self.P2_Deck = Deck(self, "P2 Deck", "Player 2", [])
        self.P1_Exile = Place(self, "P1 Exile", "Player 1")
        self.P2_Exile = Place(self, "P2 Exile", "Player 2")
        self.list_graphic_places = [self.P1_Field, self.P2_Field, self.P1_Hand, self.P2_Hand]
        self.place_mapping = {
            self.P1_Field: {"Player 1": "Friendly Field", "Player 2": "Opposing Field"},
            self.P2_Field: {"Player 1": "Opposing Field", "Player 2": "Friendly Field"},
            self.P1_Hand: {"Player 1": "Friendly Hand", "Player 2": "Opposing Hand"},
            self.P2_Hand: {"Player 1": "Opposing Hand", "Player 2": "Friendly Hand"},
            self.P1_Bench: {"Player 1": "Friendly Bench", "Player 2": "Opposing Bench"},
            self.P2_Bench: {"Player 1": "Opposing Bench", "Player 2": "Friendly Bench"},
            self.P1_Hospital: {"Player 1": "Friendly Hospital", "Player 2": "Opposing Hospital"},
            self.P2_Hospital: {"Player 1": "Opposing Hospital", "Player 2": "Friendly Hospital"},
            self.P1_Deck: {"Player 1": "Friendly Deck", "Player 2": "Opposing Deck"},
            self.P2_Deck: {"Player 1": "Opposing Deck", "Player 2": "Friendly Deck"},
            self.P1_Exile: {"Player 1": "Friendly Exile", "Player 2": "Opposing Exile"},
            self.P2_Exile: {"Player 1": "Opposing Exile", "Player 2": "Friendly Exile"},
        }
        self.dict_players_places = {
            "Player 1": {
            "Friendly Field": self.P1_Field,
            "Friendly Hand": self.P1_Hand,
            "Friendly Bench": self.P1_Bench,
            "Friendly Hospital": self.P1_Hospital,
            "Friendly Deck": self.P1_Deck,
            "Friendly Exile": self.P1_Exile,
            "Opposing Field": self.P2_Field,
            "Opposing Hand": self.P2_Hand,
            "Opposing Bench": self.P2_Bench,
            "Opposing Hospital": self.P2_Hospital,
            "Opposing Deck": self.P2_Deck,
            "Opposing Exile": self.P2_Exile,
            },
            "Player 2": {
            "Friendly Field": self.P2_Field,
            "Friendly Hand": self.P2_Hand,
            "Friendly Bench": self.P2_Bench,
            "Friendly Hospital": self.P2_Hospital,
            "Friendly Deck": self.P2_Deck,
            "Friendly Exile": self.P2_Exile,
            "Opposing Field": self.P1_Field,
            "Opposing Hand": self.P1_Hand,
            "Opposing Bench": self.P1_Bench,
            "Opposing Hospital": self.P1_Hospital,
            "Opposing Deck": self.P1_Deck,
            "Opposing Exile": self.P1_Exile,
            }
        }
    
    def send(self, player, instructions):
        print(f"Putting {instructions} in queue of {player}")
        self.dict_queues[self.dict_addr[player]].put(json.dumps(instructions))

    def start_game(self, dict_addr, dict_queues):
        self.dict_addr = dict_addr
        self.dict_queues = dict_queues
        self.round = 0
        self.current_turn = "1st"
        self.thinking = {"Player 1": [0, 0], "Player 2": [0, 0]}
        self.bonus_thinking = {"Player 1": 0, "Player 2": 0}
        self.advanced_thinking = {"Player 1": 0, "Player 2": 0}
        self.score = {"Player 1": 0, "Player 2": 0}
        self.two_goals = {"Player 1": False, "Player 2": False}
        self.last_chance_card = {"Player 1": None, "Player 2": None}
        self.only_highest_attack = False
        self.force_random = False
        self.waiting_for_target = False
        self.no_cancel = False
        self.active_player = "Player 1"
        self.last_chance = False
        self.n_cards_played_this_turn = 0
        self.start_new_round()
        self.send("Player 1", {"action": "update_round", "round": self.round, "turn": "1st", "active_player": self.active_player})
        self.send("Player 2", {"action": "update_round", "round": self.round, "turn": "1st", "active_player": self.active_player})
        self.send("Player 1", {"action": "update_thinking", "thinking": self.thinking["Player 1"]})
        self.send("Player 2", {"action": "update_thinking", "thinking": self.thinking["Player 2"]})
        self.dict_players_places[self.active_player]["Friendly Deck"].draw()
        self.send(self.active_player, {"action": "interact"})
        other_player = "Player 1" if self.active_player == "Player 2" else "Player 2"
        self.send(other_player, {"action": "dont_interact"})

    def end_turn_base(self):
        self.force_random = True
        if not self.last_chance:
            for card in self.dict_players_places[self.active_player]["Friendly Field"]:
                if card in self.dict_players_places[self.active_player]["Friendly Field"]:
                    card.effect(step.end_turn, card)
        self.force_random = False
        self.n_cards_played_this_turn = 0
        self.send(self.active_player, {"action": "deactivate_all"})
        self.send(self.active_player, {"action": "dont_interact"})

    def end_turn_first_player(self):
        self.end_turn_base()
        self.current_turn = "2nd"
        self.active_player = "Player 1" if self.active_player == "Player 2" else "Player 2"
        self.send("Player 1", {"action": "update_round", "round": self.round, "turn": "2nd", "active_player": self.active_player})
        self.send("Player 2", {"action": "update_round", "round": self.round, "turn": "2nd", "active_player": self.active_player})
        self.dict_players_places[self.active_player]["Friendly Deck"].draw()
        self.send(self.active_player, {"action": "interact"})
        self.send(self.active_player, {"action": "activate_all"})
        for card in self.dict_players_places[self.active_player]["Friendly Field"]:
            card.tired = False
        
    def end_turn_second_player(self):
        self.end_turn_base()
        next_player = "Player 1" if self.active_player == "Player 2" else "Player 2"
        print(f"End of round {self.round}")
        self.perform_last_chance()
        print(f"Start of round {self.round + 1}")
        self.start_new_round()
        self.active_player = next_player
        self.current_turn = "1st"
        self.send("Player 1", {"action": "update_round", "round": self.round, "turn": "1st", "active_player": self.active_player})
        self.send("Player 2", {"action": "update_round", "round": self.round, "turn": "1st", "active_player": self.active_player})
        self.send("Player 1", {"action": "update_thinking", "thinking": self.thinking["Player 1"]})
        self.send("Player 2", {"action": "update_thinking", "thinking": self.thinking["Player 2"]})
        self.dict_players_places[self.active_player]["Friendly Deck"].draw()
        self.send(self.active_player, {"action": "interact"})
        self.send(self.active_player, {"action": "activate_all"})

    def perform_last_chance(self):
        self.last_chance = True
        first_activating_player = "Player 1" if self.active_player == "Player 2" else "Player 2"
        second_activating_player = "Player 1" if first_activating_player == "Player 2" else "Player 2"
        done_dict = {"Player 1": False, "Player 2": False}
        for player in [first_activating_player, second_activating_player]:
            self.active_player = player
            self.send("Player 1", {"action": "update_round", "round": self.round, "turn": "LC", "active_player": self.active_player})
            self.send("Player 2", {"action": "update_round", "round": self.round, "turn": "LC", "active_player": self.active_player})
            self.send(player, {"action": "interact"})
            print(f"Last chance for {player}")
            while not done_dict[player]:
                target_place, target_number = self.ask_for_target(player, ["Friendly Hand"])
                if target_place == "Infos":
                    print(f"Last chance for {player} done")
                    done_dict[player] = True
                    self.send(player, {"action": "dont_interact"})
                elif target_place == "Friendly Hand":
                    card = self.dict_players_places[player]["Friendly Hand"][target_number]
                    friendly_field = self.dict_players_places[player]["Friendly Field"]
                    reduction = len([friendly_field[i] for i in range(len(friendly_field)) if key.reduce_gear_cost in friendly_field[i].all_keywords()]) if self.type == typecard.gear else 0
                    real_cost = max(self.cost - reduction, 0)
                    if key.last_chance in card.all_keywords() and real_cost < self.thinking[player][0] + int(self.round / 2):
                        if card == self.last_chance_card[player]:
                            self.last_chance_card[player] = None
                            self.advanced_thinking[player] = 0
                            self.send(player, {"action": "change_position", "place": "Friendly Hand", "number": target_number, "new_position": pos.highlighted})
                        else:
                            self.last_chance_card[player] = card
                            self.advanced_thinking[player] = real_cost - self.thinking[player][0]
                            self.send(player, {"action": "change_position", "place": "Friendly Hand", "number": target_number, "new_position": pos.none})
                time.sleep(0.1)
        for player in [first_activating_player, second_activating_player]:
            self.active_player = player
            if self.last_chance_card[player] != None:
                self.send(player, {"action": "interact"})
                if self.last_chance_card[player].type == typecard.player:
                    if self.last_chance_card[first_activating_player].attack >= self.last_chance_card[first_activating_player].defense:
                        self.last_chance_card[first_activating_player].play_effect(pos.attack)
                    else:
                        self.last_chance_card[first_activating_player].play_effect(pos.defense)
                else:
                    self.last_chance_card[player].play_effect(pos.none)
                self.send(player, {"action": "dont_interact"})
        self.last_chance = False

    def start_new_round(self):
        self.round += 1
        self.thinking["Player 1"] = [self.round + self.bonus_thinking["Player 1"] - self.advanced_thinking["Player 1"], self.round + self.bonus_thinking["Player 1"]]
        self.thinking["Player 2"] = [self.round + self.bonus_thinking["Player 2"] - self.advanced_thinking["Player 2"], self.round + self.bonus_thinking["Player 2"]]
        self.last_chance_card = {"Player 1": None, "Player 2": None}
        self.advanced_thinking = {"Player 1": 0, "Player 2": 0}
        if self.round - 1 > 1:
            total_attack_P1 = sum([card.attack for card in self.P1_Field if card.position == pos.attack])
            total_attack_P2 = sum([card.attack for card in self.P2_Field if card.position == pos.attack])
            total_defense_P1 = sum([card.defense for card in self.P1_Field if card.position == pos.defense])
            total_defense_P2 = sum([card.defense for card in self.P2_Field if card.position == pos.defense])
            if total_attack_P1 > total_defense_P2 and (not ((total_attack_P2 > total_attack_P1) & self.only_highest_attack)):
                self.score_goal("Player 1")
            if total_attack_P2 > total_defense_P1  and (not ((total_attack_P1 > total_attack_P2) & self.only_highest_attack)):
                self.score_goal("Player 2")
        can_leave_bench = len([card for card in self.P1_Field if key.no_leaving_bench in card.all_keywords()]) + len([card for card in self.P2_Field if key.no_leaving_bench in card.all_keywords()]) == 0
        while len(self.P1_Field) < 5 and len(self.P1_Bench) > 0 and can_leave_bench:
            card = self.P1_Bench[0]
            card.move_to(self.P1_Field)
            if card.attack >= card.defense:
                card.change_position(pos.attack)
            else:
                card.change_position(pos.defense)
        while len(self.P2_Field) < 5 and len(self.P2_Bench) > 0 and can_leave_bench:
            card = self.P2_Bench[0]
            card.move_to(self.P2_Field)
            if card.attack >= card.defense:
                card.change_position(pos.attack)
            else:
                card.change_position(pos.defense)
            

    def score_goal(self, player):
        other_player = "Player 1" if player == "Player 2" else "Player 2"
        player_field = self.dict_players_places[player]["Friendly Field"]
        other_field = self.dict_players_places[player]["Opposing Field"]
        no_goals = len([card for card in other_field if key.no_opposing_goals in card.all_keywords()]) > 0
        two_goals = self.two_goals[player]
        score_increase = 1 if not two_goals else 2
        if not no_goals:
            print(f"Goal ({score_increase}) for {player}")
            self.score[player] += score_increase
            self.send(player, {"action": "update_score", "P1_score": self.score["Player 1"], "P2_score": self.score["Player 2"]})
            self.send(other_player, {"action": "update_score", "P1_score": self.score["Player 1"], "P2_score": self.score["Player 2"]})
            for card in player_field:
                card.effect(step.goal_scored, card)
                
    def remove_goal(self, player):
        other_player = "Player 1" if player == "Player 2" else "Player 2"
        if self.score[player] > 0:
            print(f"Goal removed for {player}")
            self.score[player] -= 1
        self.send(player, {"action": "update_score", "P1_score": self.score["Player 1"], "P2_score": self.score["Player 2"]})
        self.send(other_player, {"action": "update_score", "P1_score": self.score["Player 1"], "P2_score": self.score["Player 2"]})

    def add_card_gameboard(self, card_name, place):
        dict_places = self.get_gameboard_places_from_game_places(place)
        for player in dict_places.keys():
            if not dict_places[player] == "Opposing Hand":
                self.send(player, {"action": "create", "card_name": card_name, "place": dict_places[player]})

    def remove_card_gameboard(self, card):
        dict_places = self.get_gameboard_places_from_game_places(card.place)
        for player in dict_places.keys():
            if not dict_places[player] == "Opposing Hand":
                self.send(player, {"action": "move", "place": dict_places[player], "number": card.number})

    def move_card_gameboard(self, card, new_place):
        number = card.number
        dict_places = self.get_gameboard_places_from_game_places(card.place)
        dict_new_places = self.get_gameboard_places_from_game_places(new_place)
        for player in dict_places.keys():
            if not dict_places[player] == "Opposing Hand":
                if not dict_new_places[player] == "Opposing Hand":
                    self.send(player, {"action": "move", "place": dict_places[player], "number": number, "new_place": dict_new_places[player]})
                else:
                    self.remove_card_gameboard(card.place, number)
            else:
                if not dict_new_places[player] == "Opposing Hand":
                    self.add_card_gameboard(card.place[number].name, new_place)

    def get_gameboard_places_from_game_places(self, place):
        return self.place_mapping.get(place, {})

    def activate_buttons(self, card):
        dict_places = self.get_gameboard_places_from_game_places(card.place)
        self.send(self.active_player, {"action": "activate_buttons", "place": dict_places[self.active_player], "number": card.number})
        
    def deactivate_buttons(self, card):
        dict_places = self.get_gameboard_places_from_game_places(card.place)
        self.send(self.active_player, {"action": "deactivate_buttons", "place": dict_places[self.active_player], "number": card.number})

    def send_to_show(self, player, place_name, have_to_select=False):
        place = self.dict_players_places[player][place_name]
        list_str = [str(card) for card in place]
        self.send(player, {"action": "show_button", "place": place_name, "list": list_str, "have_to_select": have_to_select, "select_for": ""})

    def injure(self, card):
        target_hospital = self.dict_players_places[card.owner]["Friendly Hospital"]
        card.move_to(target_hospital)

    def injure_all(self, array_cards):
        for card in array_cards:
            card.reset()
            self.injure(card)

    def injure_step(self, array_cards):
        self.injure_all(array_cards)
        for card in array_cards:
            card.effect(step.injury, card)
            card.remove_gear(change_stats=False)
            card.keywords = card.init_keywords
        other_player = "Player 1" if self.active_player == "Player 2" else "Player 2"
        for player in [other_player, self.active_player]:
            for card in self.dict_players_places[player]["Friendly Field"]:
                for n in range(len([card for card in array_cards if card.owner == player])):
                    card.effect(step.injured_friend, card)
                for n in range(len([card for card in array_cards if card.owner != player])):
                    card.effect(step.injured_opponent, card)

    def summon(self, player, card, position=pos.none):
        self.add_card_in_holder(card, player)
        card.play_effect(position, forced=True)
        return card

    def ask_for_target(self, player, places, have_to_select=False):
        if player == self.active_player or self.active_player == "Both":
            print(f"Ask for target for {player}")
            tag = random.randint(1, 100000)
            self.waiting_for_target = True
            self.send(player, {"action": "ask_for_target", "tag": tag, "place": places, "have_to_select": have_to_select})
            print(f"Waiting for target from {player}")
            while self.targets[tag][0] == "" and self.targets[tag][1] == 0:
                time.sleep(0.1)
            target_place, target_number = self.targets[tag]
            print(f"Target for {player}: {target_place} {target_number}")
            self.targets[tag] = ["", 0]
            self.waiting_for_target = False
        else:
            real_places = [self.dict_players_places[player][place] for place in places if len(self.dict_players_places[player][place]) > 0]
            if len(real_places) == 0:
                target_place = "Infos"
                target_number = -999
            else:
                place_number = random.randint(0, len(real_places) - 1)
                target_place = real_places[place_number]
                target_number = random.randint(0, len(self.dict_players_places[player][target_place]) - 1)
        return target_place, target_number

    def act_on(self, instruction, player):
        if instruction["action"] == "show_button":
            self.send_to_show(player, instruction["name"])
        if instruction["action"] == "get_deck_size":
            deck = self.P1_Deck if instruction["player"] == "Player 1" else self.P2_Deck
            self.send(player, {"action": "deck_size", "size": len(deck)})
        if instruction["action"] == "target":
            self.targets[instruction["tag"]] = [instruction["place"], instruction["number"]]
        if instruction["action"] == "main_action":
            card = self.dict_players_places[player][instruction["place"]][instruction["number"]]
            if instruction["place"] == "Friendly Hand":
                friendly_field = self.dict_players_places[player]["Friendly Field"]
                reduction = len([friendly_field[i] for i in range(len(friendly_field)) if key.reduce_gear_cost in friendly_field[i].all_keywords()]) if self.type == typecard.gear else 0
                real_cost = max(self.cost - reduction, 0)
                if self.thinking[player][0] >= real_cost:
                    if card.type == typecard.player:
                        self.Game.send({"action": "activate", "place": card.place.name, "number": card.number})
                        self.Game.send({"action": "ask_for_position", "place": card.place.name, "number": card.number})
                    else:
                        card.play_effect(pos.none)
            if instruction["place"] == "Friendly Field":
                if card.tired == False:
                    self.send(player, {"action": "position_decision", "place": instruction["place"], "number": instruction["number"]})
        if instruction["action"] == "position_chosen":
            card = self.dict_players_places[player][instruction["place"]][instruction["number"]]
            card.play_effect(instruction["position"])
        if instruction["action"] == "info_button":
            if self.current_turn == "1st":
                self.end_turn_first_player()
            else:
                self.end_turn_second_player()
        if instruction["action"] == "attack":
            attacker = self.dict_players_places[player]["Friendly Field"][instruction["number"]]
            if attacker.tired == False and len(self.dict_players_places[player]["Opposing Field"]) > 0:
                target_place, target_number = self.ask_for_target(player, ["Opposing Field"])
                defender = self.dict_players_places[player][target_place][target_number]
                if (defender.position == pos.defense or len([card for card in self.dict_players_places[player]["Opposing Field"] if card.position == pos.defense]) == 0 or key.flying in self.all_keywords()) and not key.untargetable_combat in defender.all_keywords():
                    attacker.combat(defender)
        if instruction["action"] == "defense":
            attacker = self.dict_players_places[player]["Friendly Field"][instruction["number"]]
            if attacker.tired == False and len(self.dict_players_places[player]["Opposing Field"]) > 0 and key.defender_attack in attacker.all_keywords():
                target_place, target_number = self.ask_for_target(player, ["Opposing Field"])
                defender = self.dict_players_places[player][target_place][target_number]
                if (defender.position == pos.defense or len([card for card in self.dict_players_places[player]["Opposing Field"] if card.position == pos.defense]) == 0 or key.flying in self.all_keywords()) and not key.untargetable_combat in defender.all_keywords():
                    attacker.combat(defender)
        if instruction["action"] == "position_decision":
            card = self.dict_players_places[player][instruction["place"]][instruction["number"]]
            if not key.stuck_attack in card.all_keywords() or key.stuck_defense in card.all_keywords():
                card.tired = True
                if card.position == pos.attack:
                    card.change_position(pos.defense)
                else:
                    card.change_position(pos.attack)
        if instruction["action"] == "chose_card_to_play":
            place = self.dict_players_places[player][instruction["place"]]
            for card in place:
                if card.name == instruction["card"] and self.dict_card_choices[instruction["select_for"]] == [] and not card.name == instruction["select_for"]:
                    self.dict_card_choices[instruction["select_for"]] = [card.number]