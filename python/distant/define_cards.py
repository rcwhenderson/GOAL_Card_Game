from card_classes import Player, Gear, Tactic
from tools import *

dict_wildlife = {}
dict_historical = {}
dict_fantasy = {}
dict_futuristic = {}
dict_monstruous = {}

def effect_ant(step_given, itself, game):
    return
def Ant():
    return Player(ID.wildlife, "Ant", rare.substitute, 1, 1, 0, "", effect_ant, [])

dict_wildlife["Ant"] = Ant