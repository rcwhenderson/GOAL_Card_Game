import time
import json

class GOALGame:
    def __init__(self):
        self.ready = 0
    
    def send(self, player, instructions):
        self.dict_queues[self.dict_addr[player]].put(json.dumps(instructions))

    def start_game(self, dict_addr, dict_queues):
        self.dict_addr = dict_addr
        self.dict_queues = dict_queues
        self.active_player = "Player 1"
        self.send(self.active_player, {"action": "interact"})
    
    def act_on(self, instruction, player):
        pass