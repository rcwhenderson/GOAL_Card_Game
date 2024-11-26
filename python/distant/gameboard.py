from tkinter import *
from tkinter import ttk
import numpy as np
import socket
import ssl
import json
from display_places import GraphicPlace, ButtonPlace, GraphicDeck, GenInfo, get_curr_screen_geometry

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
        
    def act_on(self, instruction):
        if instruction["action"] == "interact":
            self.interactable = True
            
    def send(self, instruction):
        self.socket.sendall(json.dumps(instruction).encode('utf-8'))