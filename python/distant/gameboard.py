from tkinter import *
from tkinter import ttk
import numpy as np
import socket
import ssl
import json
import time
import queue
from tools import *
from display_places import GraphicPlace, ButtonPlace, GraphicDeck, GenInfo, OpponentInfo
from define_cards import dict_fantasy, dict_futuristic, dict_historical, dict_monstrous, dict_wildlife
dict_all = {**dict_fantasy, **dict_futuristic, **dict_historical, **dict_monstrous, **dict_wildlife}
    
class Gameboard:
    def __init__(self, root, content, screen_width, screen_height, socket, player, queue):
        self.socket = socket
        self.player = player
        self.opposing_player = "Player 1" if player == "Player 2" else "Player 2"
        self.root = root
        self.content = content
        self.queue = queue
        self.required_message = ""
        self.card_width = 150/1536*screen_width
        self.card_height = 220/864*screen_height
        self.hand_width = 1150/1536*screen_width
        self.hand_height = 240/864*screen_height
        self.create_board()
        self.interactive = False
        self.targeting = False
        self.choosing_position = False
        self.target_place = ""
        self.target_number = -999
        self.chosen_position = pos.none
        self.indicator_target = IntVar()
        self.indicator_target.set(0)
        self.indicator_choosing_position = IntVar()
        self.indicator_choosing_position.set(0)

    def get_target(self, places, have_to_select=False):
        self.targeting = True
        while True:
            self.root.wait_variable(self.indicator_target)
            self.indicator_target.set(0)
            if self.target_place in places or (self.target_place == "Infos" and not have_to_select):
                chosen_target_place = self.target_place
                chosen_target_number = self.target_number
                self.target_place = ""
                self.target_number = -999
                self.targeting = False
                return chosen_target_place, chosen_target_number
    
    def get_position_for_choice(self):
        self.choosing_position = True
        self.root.wait_variable(self.indicator_choosing_position)
        position_to_send = self.chosen_position
        self.chosen_position = pos.none
        self.choosing_position = False
        return position_to_send
    
    def create_board(self):
        self.opposing_field = GraphicPlace(self, self.content, "mistyrose", 0, 0, self.hand_width, self.hand_height, "Opposing Field")
        self.friendly_field = GraphicPlace(self, self.content, "honeydew", 1, 0, self.hand_width, self.hand_height, "Friendly Field")
        self.hand = GraphicPlace(self, self.content, "azure", 2, 0, self.hand_width, self.hand_height, "Friendly Hand")
        self.opposing_box = OpponentInfo(self, self.content, "mistyrose", 0, 1, self.card_width, self.hand_height, "Opposing Team Infos")
        self.infos = GenInfo(self, self.content, "khaki", 0, 2, self.card_width, self.hand_height, "Infos")
        self.bench = ButtonPlace(self, self.content, "honeydew", 1, 1, self.card_width, self.hand_height, "Friendly Bench")
        self.hospital = ButtonPlace(self, self.content, "honeydew", 1, 2, self.card_width, self.hand_height, "Friendly Hospital")
        self.deck = GraphicDeck(self, self.content, "darkslateblue", 2, 1, self.card_width, self.hand_height, "Friendly Deck", "white")
        self.exile = ButtonPlace(self, self.content, "skyblue", 2, 2, self.card_width, self.hand_height, "Friendly Exile")
        self.dict_places = {"Opposing Field": self.opposing_field, "Friendly Field": self.friendly_field, "Friendly Hand": self.hand, "Opposing Team Infos": self.opposing_box, "Infos": self.infos, "Friendly Bench": self.bench, "Friendly Hospital": self.hospital, "Friendly Deck": self.deck, "Friendly Exile": self.exile}
        
    def act_on(self, instruction):
        if instruction["action"] == "interact":
            self.interactive = True
            self.infos.general_info_button.configure(state="normal", background="khaki")
        if instruction["action"] == "dont_interact":
            self.infos.general_info_button.configure(state="disabled", background="lightgray", foreground="black")
            self.interactive = False
        if instruction["action"] == "move":
            card = self.dict_places[instruction["place"]][instruction["number"]]
            card.move_to(self.dict_places[instruction["new_place"]])
        if instruction["action"] == "create":
            card = dict_all[instruction["card_name"]]().display_card()
            card.add_gameboard(self)
            card.move_to(self.dict_places[instruction["place"]])
        if instruction["action"] == "remove":
            card = self.dict_places[instruction["place"]][instruction["number"]]
            card.remove_from_place()
        if instruction["action"] == "give_stats":
            card = self.dict_places[instruction["place"]][instruction["number"]]
            card.give_stats(instruction["attack"], instruction["defense"])
        if instruction["action"] == "change_cost":
            card = self.dict_places[instruction["place"]][instruction["number"]]
            card.change_cost(instruction["new_cost"])
        if instruction["action"] == "show_button":
            self.dict_places[instruction["place"]].show(instruction["list"], instruction["have_to_select"], instruction["select_for"])
        if instruction["action"] == "deactivate_all":
            for card in self.friendly_field:
                card.deactivate()
        if instruction["action"] == "activate_all":
            for card in self.friendly_field:
                card.activate()
        if instruction["action"] == "deactivate":
            card = self.dict_places[instruction["place"]][instruction["number"]]
            card.deactivate()
        if instruction["action"] == "activate":
            card = self.dict_places[instruction["place"]][instruction["number"]]
            card.activate()
        if instruction["action"] == "update_round":
            player_abrev = "P1"  if instruction["active_player"] == "Player 1" else "P2"
            self.infos.display_turn.set(f"R{instruction["round"]} {player_abrev} ({instruction["turn"]})")
        if instruction["action"] == "update_thinking":
            self.infos.display_thinking.set(f"{instruction['thinking'][0]}/{instruction['thinking'][1]}")
        if instruction["action"] == "update_score":
            if self.player == "Player 1":
                self.infos.display_score.set(instruction["P1_score"])
                self.infos.display_opp_score.set(instruction["P2_score"])
            else:
                self.infos.display_score.set(instruction["P2_score"])
                self.infos.display_opp_score.set(instruction["P1_score"])
        if instruction["action"] == "ask_for_target":
            tag = instruction["tag"]
            places = instruction["place"]
            have_to_select = instruction["have_to_select"]
            target_place, target_number = self.get_target(places, have_to_select)
            self.send({"action": "target", "tag": tag, "place": target_place, "number": target_number})
        if instruction["action"] == "ask_for_position":
            position_to_send = self.get_position_for_choice()
            self.send({"action": "position_chosen", "place": instruction["place"], "number": instruction["number"], "position": position_to_send})
        if instruction["action"] == "change_position":
            card = self.dict_places[instruction["place"]][instruction["number"]]
            card.change_position(instruction["new_position"])
        if instruction["action"] == "new_description":
            card = self.dict_places[instruction["place"]][instruction["number"]]
            card.change_description(instruction["description"])
        if instruction["action"] == "position_decision":
            card = self.dict_places[instruction["place"]][instruction["number"]]
            card.position_window()
            
    def send(self, instruction):
        self.socket.sendall(json.dumps(instruction).encode('utf-8'))
        
    def get_specific_message(self, main_command):
        self.required_message = main_command
        while True:
            try:
                message = self.queue.get(timeout=1)
                if message["action"] == main_command:
                    self.required_message = ""
                    return message
                else:
                    time.sleep(0.1)
                    self.queue.put(message)
            except queue.Empty:
                print("Waiting for specific message with main command:", main_command)