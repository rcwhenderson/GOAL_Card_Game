from tkinter import *
from tkinter import ttk
import numpy as np
import socket
import ssl
import json
from tools import *
from display_places import GraphicPlace, ButtonPlace, GraphicDeck, GenInfo, get_curr_screen_geometry
from define_cards import dict_fantasy, dict_futuristic, dict_historical, dict_monstruous, dict_wildlife
dict_all = {**dict_fantasy, **dict_futuristic, **dict_historical, **dict_monstruous, **dict_wildlife}

def initialize(secure_client_socket):
    root = Tk()
    root.columnconfigure(0, weight=1)
    root.rowconfigure(0, weight=1)
    root.title("GOAL: The Card Game")
    content = ttk.Frame(root)
    content.grid(column=0, row=0, sticky=(N, S, E, W))
    content.columnconfigure(0, weight=1)
    content.rowconfigure(0, weight=1)
    content.rowconfigure(1, weight=1)
    content.rowconfigure(2, weight=1)
    style = ttk.Style()
    configure_style(style)
    
    screen_width, screen_height, x_offset, y_offset = get_curr_screen_geometry()
    
    return root, content, screen_width, screen_height, x_offset, y_offset
    
class Gameboard:
    def __init__(self, root, content, screen_width, screen_height, socket, player):
        self.socket = socket
        self.player = player
        self.root = root
        self.content = content
        self.card_width = 150/1536*screen_width
        self.card_height = 220/864*screen_height
        self.hand_width = 1150/1536*screen_width
        self.hand_height = 240/864*screen_height
        self.create_board()
        self.interactable = False
        
    def create_board(self):
        self.opposing_field = GraphicPlace(self, self.content, "mistyrose", 0, 0, self.hand_width, self.hand_height, "Opposing Field")
        self.friend_field = GraphicPlace(self, self.content, "honeydew", 1, 0, self.hand_width, self.hand_height, "Friendly Field")
        self.hand = GraphicPlace(self, self.content, "azure", 2, 0, self.hand_width, self.hand_height, "Friendly Hand")
        self.opposing_box = ButtonPlace(self, self.content, "mistyrose", 0, 1, self.card_width, self.hand_height, "Opposing Team Infos")
        self.infos = GenInfo(self, self.content, "khaki", 0, 2, self.card_width, self.hand_height, "Infos")
        self.bench = ButtonPlace(self, self.content, "honeydew", 1, 1, self.card_width, self.hand_height, "Friendly Bench")
        self.hospital = ButtonPlace(self, self.content, "honeydew", 1, 2, self.card_width, self.hand_height, "Friendly Hospital")
        self.deck = GraphicDeck(self, self.content, "darkslateblue", 2, 1, self.card_width, self.hand_height, "Friendly Deck", "white")
        self.exile = ButtonPlace(self, self.content, "skyblue", 2, 2, self.card_width, self.hand_height, "Friendly Exile")
        self.dict_places = {"Opposing Field": self.opposing_field, "Friendly Field": self.friend_field, "Friendly Hand": self.hand, "Opposing Team Infos": self.opposing_box, "Infos": self.infos, "Friendly Bench": self.bench, "Friendly Hospital": self.hospital, "Friendly Deck": self.deck, "Friendly Exile": self.exile}
        
    def act_on(self, instruction):
        if instruction["action"] == "interact":
            self.interactable = True
        if instruction["action"] == "move":
            card = self.dict_places[instruction["current_place"]][instruction["number"]]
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
            
    def send(self, instruction):
        self.socket.sendall(json.dumps(instruction).encode('utf-8'))