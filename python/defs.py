from tkinter import *
from tkinter import ttk
import numpy as np
from card_tools import *
import random
import json

dict_ID_color = {"WILDLIFE": "peachpuff", "HISTORICAL": "lightsteelblue", "FANTASY": "lemonchiffon", "FUTURISTIC": "palegreen", "MONSTRUOUS": "silver"}
dict_pos_color = {"ATTACK": "red", "DEFENSE": "limegreen", "NONE": "grey", "HIGHLIGHTED": "gold", "COMBAT": "orange"}
dict_rare_color = {"SUBSTITUTE": "black", "STARTER": "darkviolet", "STAR": "chocolate"}

def configure_style(style):
    style.theme_use("alt")
    for ID in dict_ID_color:
        for rare in dict_rare_color:
            style.configure("Name."+ID+"."+rare+".TButton", background=dict_ID_color[ID], font=("Arial", 9, "bold"), foreground=dict_rare_color[rare])
            style.configure("Name."+ID+"."+rare+".TLabel", background=dict_ID_color[ID], font=("Arial", 9, "bold"), foreground=dict_rare_color[rare])
        style.configure("Player."+ID+".TLabel", background=dict_ID_color[ID], font=("Arial", 8, "bold"), anchor="center", foreground="darkred")
        style.configure("Tactic."+ID+".TLabel", background=dict_ID_color[ID], font=("Arial", 8, "bold"), anchor="center", foreground="darkgreen")
        style.configure("Gear."+ID+".TLabel", background=dict_ID_color[ID], font=("Arial", 8, "bold"), anchor="center", foreground="darkblue")
        style.configure("Descr."+ID+".TLabel", background=dict_ID_color[ID], anchor="center", font=("Arial", 9, "bold"))
        style.configure("Cost."+ID+".TLabel", background=dict_ID_color[ID], font=("Arial", 10), foreground="darkblue")
        style.configure("Inner"+ID+".TFrame", background=dict_ID_color[ID])
    style.configure("Attack.TButton", background="lightcoral", foreground="darkred", font=("Arial", 8, "bold"))
    style.configure("BigAttack.TButton", background="lightcoral", foreground="darkred", font=("Arial", 24, "bold"))
    style.map("Attack.TButton", background=[("disabled", "mistyrose")], foreground=[("disabled", "darkred")])
    style.configure("Defense.TButton", background="greenyellow", foreground="darkgreen", font=("Arial", 8, "bold"))
    style.configure("BigDefense.TButton", background="greenyellow", foreground="darkgreen", font=("Arial", 24, "bold"))
    style.map("Defense.TButton", background=[("disabled", "mintcream")], foreground=[("disabled", "darkgreen")])
    style.configure("Friendly.TFrame", background="honeydew")
    style.configure("Opposing.TFrame", background="mistyrose")
    style.configure("Friendly.TLabel", background="honeydew")
    style.configure("Opposing.TLabel", background="mistyrose")
    style.configure("Friendly.TButton", background="honeydew")
    style.configure("Opposing.TButton", background="mistyrose")
    style.configure("Deck.TFrame", background="darkslateblue")
    style.configure("Deck.TButton", background="darkslateblue", foreground="white")
    style.configure("Deck.TLabel", background="darkslateblue", foreground="white")
    style.configure("Exile.TFrame", background="skyblue")
    style.configure("Exile.TButton", background="skyblue")
    style.configure("Hand.TFrame", background="lavender")
    style.configure("General.TButton", background="khaki")
    style.configure("General.TLabel", background="khaki")
    style.configure("Thinking.TLabel", background="khaki", foreground="darkblue", font=("Arial", 12, "bold"))
    style.configure("Instructions.TLabel", background="khaki", font=("Arial", 10))
    style.configure("FriendlyScore.TLabel", background="khaki", foreground="darkgreen", font=("Arial", 12, "bold"))
    style.configure("OpposingScore.TLabel", background="khaki", foreground="darkred", font=("Arial", 12, "bold"))
    style.configure("End.TLabel", background="khaki", font=("Arial", 24, "bold"))
    style.configure("End.TButton", background="khaki", font=("Arial", 24, "bold"))

class Player:
    def __init__(self, Identity, Name, Rarity, Cost, ATK, DEF, Description, Effect, Keywords, Position=pos.none):
        self.ID = Identity
        self.name = Name
        self.rare = Rarity
        self.cost = Cost
        self.attack = ATK
        self.defense = DEF
        self.descript = Description
        self.init_descript = Description
        self.effect = Effect
        self.position = Position
        self.init_attack = ATK
        self.init_defense = DEF
        self.init_descript = Description
        self.init_effect = Effect
        self.init_cost = Cost
        self.graphic = None
        self.tired = True
        self.number = -999
        self.place = None
        self.holder_number = -999
        self.keywords = Keywords
        self.init_keywords = Keywords
        self.gear = None
        self.owner = None

    def all_keywords(self):
        if self.gear == None:
            return self.keywords
        else:
            return self.keywords + self.gear.keywords

    def add_to_game(self, game):
        self.game = game

    def give_stats(self, attack_number, defense_number):
        self.attack = self.attack + attack_number
        self.defense = self.defense + defense_number
        if self.attack < 0:
            self.attack = 0
            if (self.defense > 0) and (key.change_pos_if_injured in self.all_keywords()):
                self.change_position(pos.defense)
        if self.defense < 0:
            self.defense = 0
            if (self.attack > 0) and (key.change_pos_if_injured in self.all_keywords()):
                self.change_position(pos.attack)
        if (attack_number < 0) or (defense_number < 0):
            self.effect(step.lost_stat, self, self.game)
        if self.place in [self.game.friendly_field, self.game.opposing_field, self.game.friendly_hand]:
            self.redisplay()

    def give_position_stat(self, number):
        if self.position == pos.attack:
            self.give_stats(number, 0)
        if self.position == pos.defense:
            self.give_stats(0, number)

    def get_position_stat(self):
        if self.position == pos.attack:
            return self.attack
        if self.position == pos.defense:
            return self.defense

    def change_position(self, new_position):
        if new_position == pos.attack:
            if not self.tired:
                self.attack_button.state(["!disabled"])
                self.defense_button.state(["disabled"])
            else:
                self.attack_button.state(["disabled"])
                self.defense_button.state(["disabled"])
        if new_position == pos.defense:
            if not self.tired:
                self.attack_button.state(["disabled"])
                self.defense_button.state(["!disabled"])
            else:
                self.attack_button.state(["disabled"])
                self.defense_button.state(["disabled"])
        self.position = new_position
        self.graphic.configure(bg=dict_pos_color[new_position])

    def should_die(self):
        if self.position == pos.defense:
            return self.defense <= 0
        elif self.position == pos.attack:
            return self.attack <= 0
        else:
            return False

    def ask_change_position(self):
        self.game.info.popup = Toplevel(self.game.root)
        self.game.info.popup.title("Change Position")
        self.game.info.popup.configure(bg="khaki")
        
        message_label = ttk.Label(self.game.info.popup, text="Do you want to change the position?", style="End.TLabel", background="khaki")
        message_label.grid(row=0, column=0, columnspan=2, padx=10, pady=10)
        style_button = "BigAttack.TButton" if self.position == pos.defense else "BigDefense.TButton"
        end_button = ttk.Button(self.game.info.popup, text="Change Position", command=self.change_button_effect, style=style_button)
        end_button.grid(row=1, column=0, padx=10, pady=10, sticky=(N, S, E, W))
        
        cancel_button = ttk.Button(self.game.info.popup, text="Cancel", command=self.game.info.popup.destroy, style="End.TButton")
        cancel_button.grid(row=1, column=1, padx=10, pady=10, sticky=(N, S, E, W))
        
        for i in range(2):
            self.game.info.popup.grid_columnconfigure(i, weight=1)
        self.game.info.popup.grid_rowconfigure(1, weight=1)

    def change_button_effect(self):
            self.tired = True
            self.game.changed_pos_free = True
            if (self.position == pos.attack) and not (key.stuck_attack in self.all_keywords()):
                self.change_position(pos.defense)
            elif (self.position == pos.defense) and not (key.stuck_defense in self.all_keywords()):
                self.change_position(pos.attack)
            self.game.info.popup.destroy()

    def name_button_effect(self):
        if not self.game.deck_selection:
            thinking = self.game.info.P1_thinking[0] if self.game.friendly_hand.owner == "P1" else self.game.info.P2_thinking[0]
        if self.game.deck_selection:
            n_cards_already = len([card for card in self.game.selected_cards if card.ID == self.ID])
            n_same_cards_already = len([card for card in self.game.selected_cards if card.name == self.name])
            limit_cards = 3 if self.rare == rare.substitute else (2 if self.rare == rare.starter else 1)
            limit_ID = 15 if self.importance == "main" else (9 if self.importance == "secondary" else 6)
            if (n_cards_already < limit_ID) and (n_same_cards_already < limit_cards):
                self.game.selected_cards.append(self)
            self.game.update_selected_treeview()
        elif (self.place == self.game.friendly_hand) & (self.cost <= thinking) & (self.game.state == state.base) & (not self.game.last_chance):
            self.attack_button.state(["!disabled"])
            self.defense_button.state(["!disabled"])
            self.game.state = state.playing
            self.game.info.update_instructions("Choose the position to play it")
            self.game.info.general_info_button.configure(text="I don't want to play it")
        elif (self.place == self.game.friendly_field) & (self.game.state == state.base) & (not self.tired) & (not self.game.changed_pos_free) & (not self.game.last_chance):
            self.ask_change_position()
        elif (self.game.state == state.targeting):
            self.game.target = self
            self.game.indicator_target.set(1)
        elif (self.place == self.game.friendly_hand) & (self.game.state == state.base) & (self.game.last_chance) & (self.cost <= thinking + int(self.game.info.turn/2)) & (key.last_chance in self.keywords):
            if self.owner == "P1":
                if self.game.card_last_chance_P1 == None:
                    self.change_position(pos.highlighted)
                    self.game.card_last_chance_P1 = self
                    self.game.advanced_thinking_P1 = max(self.cost - thinking, 0)
                elif self.game.card_last_chance_P1 == self:
                    self.game.card_last_chance_P1.change_position(pos.none)
                    self.game.card_last_chance_P1 = None
                    self.game.advanced_thinking_P1 = 0
                elif self.game.card_last_chance_P1 != None:
                    self.game.card_last_chance_P1.change_position(pos.none)
                    self.game.card_last_chance_P1 = None
                    self.change_position(pos.highlighted)
                    self.game.card_last_chance_P1 = self
                    self.game.advanced_thinking_P1 = max(self.cost - thinking, 0)
            else:
                if self.game.card_last_chance_P2 == None:
                    self.change_position(pos.highlighted)
                    self.game.card_last_chance_P2 = self
                    self.game.advanced_thinking_P2 = max(self.cost - thinking, 0)
                elif self.game.card_last_chance_P2 == self:
                    self.game.card_last_chance_P2.change_position(pos.none)
                    self.game.card_last_chance_P2 = None
                    self.game.advanced_thinking_P2 = 0
                elif self.game.card_last_chance_P2 != None:
                    self.game.card_last_chance_P2.change_position(pos.none)
                    self.game.card_last_chance_P2 = None
                    self.change_position(pos.highlighted)
                    self.game.card_last_chance_P2 = self
                    self.game.advanced_thinking_P2 = max(self.cost - thinking, 0)

    def play_effect(self, position):
        from_hand = (self.place == self.game.friendly_hand)
        if from_hand:
            self.change_position(pos.highlighted)
        target_field = self.game.friendly_field if self.game.friendly_hand.owner == self.owner else self.game.opposing_field
        target_bench = self.game.friendly_bench if self.game.friendly_hand.owner == self.owner else self.game.opposing_bench
        if target_field.size < 5:
            self.move_to(target_field)
            self.game.state = state.base
        else:
            to_bench = until_target_in(self.game, [target_field], self.owner, "Chose target to send to bench to play {} in its place".format(self.name))
            if not to_bench == None:
                to_bench.move_to(target_bench)
                self.move_to(target_field)
            else:
                if from_hand:
                    self.change_position(pos.none)
                    self.defense_button.state(["disabled"])
                    self.attack_button.state(["disabled"])
        if self.place == target_field:
            if (key.speed in self.all_keywords()) and (not self.game.last_chance):
                self.tired = False
            self.change_position(position)
            if from_hand and (not self.game.last_chance):
                self.game.info.change_thinking_to(self.owner, -self.cost, diff=True)
            self.effect(step.entrance, self, self.game)
            if from_hand and (not self.game.last_chance):
                self.game.n_cards_played_this_turn += 1
                for card in self.game.friendly_field.cards:
                    if card in self.game.friendly_field.cards:
                        card.effect(step.player_played, card, self.game)
        if from_hand:
            base_sentence(self.game)
            self.game.info.general_info_button.configure(text="End turn")
        print("Player {} played by {}".format(self.name, self.owner))

    def combat_effect(self):
        position_to_return = self.position
        self.change_position(pos.highlighted)
        opponent = until_target_in(self.game, [self.game.opposing_field], self.owner, "Choose opponent of {}".format(self.name), for_combat=True)
        self.change_position(position_to_return)
        if not opponent == None:
            valid = opponent.position == pos.defense or len([card for card in self.game.opposing_field.cards if card.position == pos.defense]) == 0
            if valid or (key.flying  in self.all_keywords()):
                self.tired = True
                to_remove = []
                own_position_stat = self.get_position_stat()
                opponent_position_stat = opponent.get_position_stat()
                if not key.distance in self.all_keywords():
                    self.give_position_stat(-opponent_position_stat)
                    opponent.give_position_stat(-own_position_stat)
                else:
                    opponent.give_position_stat(-own_position_stat)
                if opponent.should_die():
                    to_remove.append(opponent)
                else:
                    opponent.effect(step.defended, opponent, self.game)
                if self.should_die():
                    to_remove.append(self)
                else:
                    self.effect(step.attacked, self, self.game)
                injure_step(self.game, to_remove)
        self.game.info.general_info_button.configure(text="End turn")

    def attack_effect(self):
        if (self.place == self.game.friendly_hand and self.game.state == state.playing) and (self.attack > 0):
            self.play_effect(pos.attack)
        elif (self.place == self.game.friendly_field and self.game.state == state.base and (not self.game.last_chance)):
            self.combat_effect()
            
    def defense_effect(self):
        if (self.place == self.game.friendly_hand and self.game.state == state.playing and self.defense > 0):
            self.play_effect(pos.defense)
        elif (self.place == self.game.friendly_field) and (key.defender_attack in self.all_keywords()) and (self.game.state == state.base)  and (not self.game.last_chance):
            self.combat_effect()
        
    def move_to(self, new_place):
        if not self.place == None:
            self.place.remove_card(self.number)
        new_place.add_card(self)
        self.place = new_place

    def tkinter_display(self, frame):
        self.graphic = Frame(frame, bg=dict_pos_color[self.position], width=self.game.card_width, height=self.game.card_height)
        self.graphic.grid_propagate(False)
        self.graphic.grid_rowconfigure(0, weight=1)
        self.graphic.grid_columnconfigure(0, weight=1)
        inner_card = ttk.Frame(self.graphic, style="Inner"+self.ID+".TFrame")
        inner_card.grid_rowconfigure(2, weight=1)
        inner_card.grid_columnconfigure(0, weight=5)
        inner_card.grid_columnconfigure(1, weight=1)
        inner_card.grid(column=0, row=0, padx=10, pady=10, sticky=(N, S, E, W))
        inner_card.bind("<Button-1>", lambda e: self.name_button_effect())
        name_wdg = ttk.Label(inner_card, text=self.name, style="Name."+self.ID+"."+self.rare+".TLabel")
        name_wdg.grid(column=0, row=0, sticky=(W))
        name_wdg.bind("<Button-1>", lambda e: self.name_button_effect())
        cost_wdg = ttk.Label(inner_card, text=self.cost, style="Cost."+self.ID+".TLabel")
        cost_wdg.grid(column=1, row=0, sticky=(E))
        cost_wdg.bind("<Button-1>", lambda e: self.name_button_effect())
        type_wdg = ttk.Label(inner_card, text="Player", style="Player."+self.ID+".TLabel")
        type_wdg.grid(column=0, row=1, columnspan=2)
        type_wdg.bind("<Button-1>", lambda e: self.name_button_effect())
        description_wdg = Text(inner_card, background=dict_ID_color[self.ID], height=80, width=80, wrap="word", font=("Arial", 10))
        description_wdg.insert(1.0, self.descript)
        apply_bold_to_all_words(description_wdg)
        description_wdg['state'] = 'disabled'
        description_wdg.grid(column=0, row=2, columnspan=2)
        description_wdg.bind("<Button-1>", lambda e: self.name_button_effect())
        play_frame = ttk.Frame(inner_card)
        play_frame.grid(column=0, row=3, columnspan=2, sticky=(N, S, E, W))
        play_frame.grid_rowconfigure(0, weight=1)
        play_frame.grid_columnconfigure(0, weight=1)
        play_frame.grid_columnconfigure(1, weight=1)
        self.attack_button = ttk.Button(play_frame, text=self.attack, style="Attack.TButton", command=self.attack_effect)
        self.attack_button.grid(column=0, row=0, sticky=(N, S, E, W))
        if (self.tired or self.position == pos.defense):
            self.attack_button.state(["disabled"])
        self.defense_button = ttk.Button(play_frame, text=self.defense, style="Defense.TButton", command=self.defense_effect)
        self.defense_button.grid(column=1, row=0, sticky=(N, S, E, W))
        if (self.tired or self.position == pos.attack):
            self.defense_button.state(["disabled"])

    def redisplay(self):
        master = self.graphic.master
        self.graphic.destroy()
        self.tkinter_display(master)
        self.graphic.grid(column=self.number, row=0, padx=5, pady=5)

    def add_gear(self, gear):
        self.gear = gear
        self.descript += "\nGEAR: " + gear.descript
        self.give_stats(gear.attack, gear.defense)
    
    def remove_gear(self):
        if not self.gear == None:
            self.descript = self.init_descript
            self.give_stats(-self.gear.attack, -self.gear.defense)
            self.gear.number = -999
            self.gear = None
            
class Tactic:
    def __init__(self, Identity, Name, Rarity, Cost, Description, Effect, Keywords, Position=pos.none):
        self.ID = Identity
        self.name = Name
        self.rare = Rarity
        self.cost = Cost
        self.descript = Description
        self.effect = Effect
        self.position = Position
        self.graphic = None
        self.number = -999
        self.place = None
        self.holder_number = -999
        self.owner = None
        self.keywords = Keywords

    def add_to_game(self, game):
        self.game = game

    def play_effect(self, position=pos.none):
        from_hand = (self.place == self.game.friendly_hand)
        self.place.remove_card(self.number)
        if from_hand and (not self.game.last_chance):
            self.game.info.change_thinking_to(self.owner, -self.cost, diff=True)
        self.effect(step.entrance, self, self.game)
        if from_hand and (not self.game.last_chance):
            self.game.n_cards_played_this_turn += 1
            for card in self.game.friendly_field.cards:
                if card in self.game.friendly_field.cards:
                    card.effect(step.tactic_played, card, self.game)
        if from_hand:
            base_sentence(self.game)
            self.game.info.general_info_button.configure(text="End turn")
        print("Tactic {} played by {}".format(self.name, self.owner))

    def name_button_effect(self):
        if not self.game.deck_selection:
            thinking = self.game.info.P1_thinking[0] if self.game.friendly_hand.owner == "P1" else self.game.info.P2_thinking[0]
        if self.game.deck_selection:
            n_cards_already = len([card for card in self.game.selected_cards if card.ID == self.ID])
            n_same_cards_already = len([card for card in self.game.selected_cards if card.name == self.name])
            limit_cards = 3 if self.rare == rare.substitute else (2 if self.rare == rare.starter else 1)
            limit_ID = 15 if self.importance == "main" else (9 if self.importance == "secondary" else 6)
            if (n_cards_already < limit_ID) and (n_same_cards_already < limit_cards):
                self.game.selected_cards.append(self)
            self.game.update_selected_treeview()
        elif (self.place == self.game.friendly_hand) & (self.cost <= thinking) & (self.game.state == state.base) & (not self.game.last_chance):
            self.play_effect()
        elif (self.game.state == state.targeting):
            self.game.target = self
            self.game.indicator_target.set(1)
        elif (self.place == self.game.friendly_hand) & (self.game.state == state.base) & (self.game.last_chance) & (self.cost <= thinking + int(self.game.info.turn/2)) & (key.last_chance in self.keywords):
            if self.owner == "P1":
                if self.game.card_last_chance_P1 == None:
                    self.change_position(pos.highlighted)
                    self.game.card_last_chance_P1 = self
                    self.game.advanced_thinking_P1 = max(self.cost - thinking, 0)
                elif self.game.card_last_chance_P1 == self:
                    self.game.card_last_chance_P1.change_position(pos.none)
                    self.game.card_last_chance_P1 = None
                    self.game.advanced_thinking_P1 = 0
                elif self.game.card_last_chance_P1 != None:
                    self.game.card_last_chance_P1.change_position(pos.none)
                    self.game.card_last_chance_P1 = None
                    self.change_position(pos.highlighted)
                    self.game.card_last_chance_P1 = self
                    self.game.advanced_thinking_P1 = max(self.cost - thinking, 0)
            else:
                if self.game.card_last_chance_P2 == None:
                    self.change_position(pos.highlighted)
                    self.game.card_last_chance_P2 = self
                    self.game.advanced_thinking_P2 = max(self.cost - thinking, 0)
                elif self.game.card_last_chance_P2 == self:
                    self.game.card_last_chance_P2.change_position(pos.none)
                    self.game.card_last_chance_P2 = None
                    self.game.advanced_thinking_P2 = 0
                elif self.game.card_last_chance_P2 != None:
                    self.game.card_last_chance_P2.change_position(pos.none)
                    self.game.card_last_chance_P2 = None
                    self.change_position(pos.highlighted)
                    self.game.card_last_chance_P2 = self
                    self.game.advanced_thinking_P2 = max(self.cost - thinking, 0)

    def tkinter_display(self, frame):
        self.graphic = Frame(frame, bg=dict_pos_color[self.position], width=self.game.card_width, height=self.game.card_height)
        self.graphic.grid_propagate(False)
        self.graphic.grid_rowconfigure(0, weight=1)
        self.graphic.grid_columnconfigure(0, weight=1)
        inner_card = ttk.Frame(self.graphic, style="Inner"+self.ID+".TFrame")
        inner_card.grid_rowconfigure(2, weight=1)
        inner_card.grid_columnconfigure(0, weight=5)
        inner_card.grid_columnconfigure(1, weight=1)
        inner_card.grid(column=0, row=0, padx=10, pady=10, sticky=(N, S, E, W))
        inner_card.bind("<Button-1>", lambda e: self.name_button_effect())
        name_wdg = ttk.Label(inner_card, text=self.name, style="Name."+self.ID+"."+self.rare+".TLabel")
        name_wdg.grid(column=0, row=0, sticky=(W))
        name_wdg.bind("<Button-1>", lambda e: self.name_button_effect())
        cost_wdg = ttk.Label(inner_card, text=self.cost, style="Cost."+self.ID+".TLabel")
        cost_wdg.grid(column=1, row=0, sticky=(E))
        cost_wdg.bind("<Button-1>", lambda e: self.name_button_effect())
        type_wdg = ttk.Label(inner_card, text="Tactic", style="Tactic."+self.ID+".TLabel")
        type_wdg.grid(column=0, row=1, columnspan=2)
        type_wdg.bind("<Button-1>", lambda e: self.name_button_effect())
        description_wdg = Text(inner_card, background=dict_ID_color[self.ID], height=80, width=80, wrap="word", font=("Arial", 10))
        description_wdg.insert(1.0, self.descript)
        apply_bold_to_all_words(description_wdg)
        description_wdg['state'] = 'disabled'
        description_wdg.grid(column=0, row=2, columnspan=2)
        description_wdg.bind("<Button-1>", lambda e: self.name_button_effect())
        return self.graphic

    def redisplay(self):
        master = self.graphic.master
        self.graphic.destroy()
        self.tkinter_display(master)
        self.graphic.grid(column=self.number, row=0, padx=5, pady=5)

    def change_position(self, new_position, bool_tkinter=True, display=None):
        self.position = new_position
        self.graphic.configure(bg=dict_pos_color[new_position])

    def move_to(self, new_place):
        if not self.place == None:
            self.place.remove_card(self.number)
        new_place.add_card(self)
        self.place = new_place

class Gear:
    def __init__(self, Identity, Name, Rarity, Cost, ATK, DEF, Description, Keywords, Position=pos.none):
        self.ID = Identity
        self.name = Name
        self.rare = Rarity
        self.cost = Cost
        self.attack = ATK
        self.defense = DEF
        self.descript = Description
        self.position = Position
        self.graphic = None
        self.number = -999
        self.place = None
        self.holder_number = -999
        self.keywords = Keywords
        self.owner = None

    def add_to_game(self, game):
        self.game = game

    def tkinter_display(self, frame):
        self.graphic = Frame(frame, bg=dict_pos_color[self.position], width=self.game.card_width, height=self.game.card_height)
        self.graphic.grid_propagate(False)
        self.graphic.grid_rowconfigure(0, weight=1)
        self.graphic.grid_columnconfigure(0, weight=1)
        inner_card = ttk.Frame(self.graphic, style="Inner"+self.ID+".TFrame")
        inner_card.grid_rowconfigure(2, weight=1)
        inner_card.grid_columnconfigure(0, weight=5)
        inner_card.grid_columnconfigure(1, weight=1)
        inner_card.grid(column=0, row=0, padx=10, pady=10, sticky=(N, S, E, W))
        inner_card.bind("<Button-1>", lambda e: self.name_button_effect())
        name_wdg = ttk.Label(inner_card, text=self.name, style="Name."+self.ID+"."+self.rare+".TLabel")
        name_wdg.grid(column=0, row=0, sticky=(W))
        name_wdg.bind("<Button-1>", lambda e: self.name_button_effect())
        cost_wdg = ttk.Label(inner_card, text=self.cost, style="Cost."+self.ID+".TLabel")
        cost_wdg.grid(column=1, row=0, sticky=(E))
        cost_wdg.bind("<Button-1>", lambda e: self.name_button_effect())
        type_wdg = ttk.Label(inner_card, text="Gear", style="Gear."+self.ID+".TLabel")
        type_wdg.grid(column=0, row=1, columnspan=2)
        type_wdg.bind("<Button-1>", lambda e: self.name_button_effect())
        description_wdg = Text(inner_card, background=dict_ID_color[self.ID], height=80, width=80, wrap="word", font=("Arial", 10))
        description_wdg.insert(1.0, self.descript)
        apply_bold_to_all_words(description_wdg)
        description_wdg['state'] = 'disabled'
        description_wdg.grid(column=0, row=2, columnspan=2)
        description_wdg.bind("<Button-1>", lambda e: self.name_button_effect())
        play_frame = ttk.Frame(inner_card)
        play_frame.grid(column=0, row=3, columnspan=2, sticky=(N, S, E, W))
        play_frame.grid_rowconfigure(0, weight=1)
        play_frame.grid_columnconfigure(0, weight=1)
        play_frame.grid_columnconfigure(1, weight=1)
        self.attack_button = ttk.Button(play_frame, text=self.attack, style="Attack.TButton")
        self.attack_button.grid(column=0, row=0, sticky=(N, S, E, W))
        self.attack_button.state(["disabled"])
        self.defense_button = ttk.Button(play_frame, text=self.defense, style="Defense.TButton")
        self.defense_button.grid(column=1, row=0, sticky=(N, S, E, W))
        self.defense_button.state(["disabled"])

    def redisplay(self):
        master = self.graphic.master
        self.graphic.destroy()
        self.tkinter_display(master)
        self.graphic.grid(column=self.number, row=0, padx=5, pady=5)

    def change_position(self, new_position):
        self.position = new_position
        self.graphic.configure(bg=dict_pos_color[new_position])

    def play_effect(self, position=pos.none):
        target_field = self.game.friendly_field if self.game.friendly_hand.owner == self.owner else self.game.opposing_field
        reduction = len([target_field.cards[i] for i in range(len(target_field.cards)) if key.reduce_gear_cost in target_field.cards[i].all_keywords()])
        real_cost = max(self.cost - reduction, 0)
        if len([target_field.cards[i] for i in range(len(target_field.cards)) if target_field.cards[i].gear == None]) > 0:
            from_hand = (self.place == self.game.friendly_hand)
            if from_hand:
                self.change_position(pos.highlighted)
            gear_target = until_target_in(self.game, [target_field], self.owner, "Choose receiver {}".format(self.name), for_gear=True)
            if from_hand:
                self.change_position(pos.none)
            if gear_target != None:
                self.place.remove_card(self.number)
                gear_target.add_gear(self)
                self.place = target_field
                self.number = gear_target.number
                if from_hand and (not self.game.last_chance):
                    self.game.n_cards_played_this_turn += 1
                    self.game.info.change_thinking_to(self.owner, -real_cost, diff=True)
                    for card in self.game.friendly_field.cards:
                        if card in self.game.friendly_field.cards:
                            card.effect(step.gear_played, card, self.game)
        else:
            self.place.remove_card(self.number)
        if from_hand:
            base_sentence(self.game)
            self.game.info.general_info_button.configure(text="End turn")
        print("Gear {} played by {}".format(self.name, self.owner))

    def name_button_effect(self):
        if not self.game.deck_selection:
            thinking = self.game.info.P1_thinking[0] if self.game.friendly_hand.owner == "P1" else self.game.info.P2_thinking[0]
            target_field = self.game.friendly_field if self.game.friendly_hand.owner == self.owner else self.game.opposing_field
            reduction = len([target_field.cards[i] for i in range(len(target_field.cards)) if key.reduce_gear_cost in target_field.cards[i].all_keywords()])
            real_cost = max(self.cost - reduction, 0)
        if self.game.deck_selection:
            n_cards_already = len([card for card in self.game.selected_cards if card.ID == self.ID])
            n_same_cards_already = len([card for card in self.game.selected_cards if card.name == self.name])
            limit_cards = 3 if self.rare == rare.substitute else (2 if self.rare == rare.starter else 1)
            limit_ID = 15 if self.importance == "main" else (9 if self.importance == "secondary" else 6)
            if (n_cards_already < limit_ID) and (n_same_cards_already < limit_cards):
                self.game.selected_cards.append(self)
            self.game.update_selected_treeview()
        elif (self.place == self.game.friendly_hand) & (real_cost <= thinking) & (self.game.state == state.base) & (not self.game.last_chance) & (len([self.game.friendly_field.cards[i] for i in range(len(self.game.friendly_field.cards)) if self.game.friendly_field.cards[i].gear == None]) > 0):
            self.play_effect()
        elif (self.game.state == state.targeting):
            self.game.target = self
            self.game.indicator_target.set(1)
        elif (self.place == self.game.friendly_hand) & (self.game.state == state.base) & (self.game.last_chance) & (real_cost <= thinking + int(self.game.info.turn/2)) & (key.last_chance in self.keywords):
            if self.owner == "P1":
                if self.game.card_last_chance_P1 == None:
                    self.change_position(pos.highlighted)
                    self.game.card_last_chance_P1 = self
                    self.game.advanced_thinking_P1 = max(real_cost - thinking, 0)
                elif self.game.card_last_chance_P1 == self:
                    self.game.card_last_chance_P1.change_position(pos.none)
                    self.game.card_last_chance_P1 = None
                    self.game.advanced_thinking_P1 = 0
                elif self.game.card_last_chance_P1 != None:
                    self.game.card_last_chance_P1.change_position(pos.none)
                    self.game.card_last_chance_P1 = None
                    self.change_position(pos.highlighted)
                    self.game.card_last_chance_P1 = self
                    self.game.advanced_thinking_P1 = max(real_cost - thinking, 0)
            else:
                if self.game.card_last_chance_P2 == None:
                    self.change_position(pos.highlighted)
                    self.game.card_last_chance_P2 = self
                    self.game.advanced_thinking_P2 = max(real_cost - thinking, 0)
                elif self.game.card_last_chance_P2 == self:
                    self.game.card_last_chance_P2.change_position(pos.none)
                    self.game.card_last_chance_P2 = None
                    self.game.advanced_thinking_P2 = 0
                elif self.game.card_last_chance_P2 != None:
                    self.game.card_last_chance_P2.change_position(pos.none)
                    self.game.card_last_chance_P2 = None
                    self.change_position(pos.highlighted)
                    self.game.card_last_chance_P2 = self
                    self.game.advanced_thinking_P2 = max(real_cost - thinking, 0)

    def move_to(self, new_place):
        if not self.place == None:
            self.place.remove_card(self.number)
        new_place.add_card(self)
        self.place = new_place

class Deck:
    def __init__(self, Game, Owner):
        self.game = Game
        self.owner = Owner
        self.cards = np.array([])
        self.size = 0
        self.display_size = IntVar()
        self.display_size.set(0)

    def draw(self):
        target_hand = self.game.friendly_hand if self.owner == self.game.friendly_player else self.game.opposing_hand
        target_exiled = self.game.friendly_exiled if self.owner == self.game.friendly_player else self.game.opposing_exiled
        target_field = self.game.friendly_field if self.owner == self.game.friendly_player else self.game.opposing_field
        if self.size > 0:
            print("Player {} draws {}".format(self.owner, self.cards[0].name))
            card = self.cards[0]
            if target_hand.size < 7:
                card.move_to(target_hand)
                for card_field in target_field.cards:
                    if card_field in target_field.cards:
                        card_field.effect(step.draw, card_field, self.game)
            else:
                card.move_to(target_exiled)
                for card_field in target_field.cards:
                    if card_field in target_field.cards:
                        card_field.effect(step.exile, card_field, self.game)

    def shuffle(self):
        np.random.shuffle(self.cards)
        for i, card in enumerate(self.cards):
            card.number = i

    def add_card(self, card):
        self.cards = np.append(self.cards, card)
        self.size += 1
        self.display_size.set(self.size)
        card.place = self
        card.number = self.size - 1

    def remove_card(self, cardindex):
        if cardindex >= 0 and cardindex < self.size:
            self.cards[cardindex].place = None
            self.cards[cardindex].number = -999
            self.cards = np.delete(self.cards, cardindex)
            self.size -= 1
            self.display_size.set(self.size)
            for i in range(self.size):
                self.cards[i].number = i

    def display(self):
        if self.owner == self.game.friendly_player:
            parent_frame = self.game.frame
            place_column = 6
            place_row = 2
        else:
            parent_frame = self.game.opposing_box.popup
            place_column = 3
            place_row = 0
        deck_background = "darkslateblue" if self.owner == self.game.friendly_player else "mistyrose"
        self.graphic = Frame(parent_frame, borderwidth=5, relief="sunken", background=deck_background, width=self.game.card_width, height=self.game.card_height)
        self.graphic.grid_propagate(False)
        self.graphic.grid(column=place_column, row=place_row, sticky=(N, S, E, W), padx=5, pady=5)
        name_deck = self.game.P1_deck if self.owner == "P1" else self.game.P2_deck
        text_content = "Deck: {}".format(name_deck) if self.owner == self.game.friendly_player else "Opposing deck"
        text_style = "Deck.TLabel" if self.owner == self.game.friendly_player else "Opposing.TLabel"
        button_style = "Deck.TButton" if self.owner == self.game.friendly_player else "Opposing.TButton"
        text_deck = ttk.Label(self.graphic, text=text_content, style=text_style)
        text_deck.grid(column=0, row=0)
        ncards = ttk.Label(self.graphic, textvariable=self.display_size, style=text_style)
        ncards.grid(column=0, row=1)
        # draw_button = ttk.Button(self.graphic, text="Draw", style=button_style, command=self.draw)
        # if self.owner == self.game.friendly_player:
        #     draw_button.grid(column=0, row=2, padx=5, pady=5)
        self.graphic.columnconfigure(0, weight=1)
        self.graphic.rowconfigure(0, weight=1)
        self.graphic.rowconfigure(1, weight=1)
        self.graphic.rowconfigure(2, weight=1)

class Hand:
    def __init__(self, Game, Owner):
        self.game = Game
        self.owner = Owner
        self.cards = np.array([])
        self.size = 0

    def add_card(self, card):
        self.cards = np.append(self.cards, card)
        card.place = self
        self.size += 1
        card.number = self.size - 1
        if self.owner == self.game.friendly_player:
            self.add_card_to_frame(card)

    def remove_card(self, cardindex):
        if cardindex >= 0 and cardindex < self.size:
            if self.owner == self.game.friendly_player:
                self.cards[cardindex].graphic.destroy()
            self.cards[cardindex].number = -999
            self.cards[cardindex].place = None
            self.cards = np.delete(self.cards, cardindex)
            self.size -= 1
            for i in range(self.size):
                self.cards[i].number = i
                self.cards[i].redisplay()

    def display(self):
        self.graphic = Frame(self.game.frame, borderwidth=5, relief="sunken", background="lavender", width=self.game.hand_width, height=self.game.hand_height)
        self.graphic.grid_propagate(False)
        self.graphic.grid(column=0, row=2, sticky=(N, S, E, W), columnspan=5, padx=5, pady=5)
        for card in self.cards:
            self.add_card_to_frame(card)

    def add_card_to_frame(self, card):
        card.tkinter_display(self.graphic)
        card.graphic.grid(column=card.number, row=0, padx=5, pady=5)

    def exile(self):
        if self.size > 0:
            target_exiled = self.game.friendly_exiled if self.owner == self.game.friendly_player else self.game.opposing_exiled
            target_field = self.game.friendly_field if self.owner == self.game.friendly_player else self.game.opposing_field
            cancel_status = self.game.no_cancel
            self.game.no_cancel = True
            to_exile = until_target_in(self.game, [self], self.owner, "Choose card to exile")
            self.game.no_cancel = cancel_status
            if not to_exile == None:
                to_exile.move_to(target_exiled)
                for card_field in target_field.cards:
                    if card_field in target_field.cards:
                        card_field.effect(step.exile, card_field, self.game)

class Field:
    def __init__(self, Game, Owner):
        self.game = Game
        self.owner = Owner
        self.cards = np.array([])
        self.size = 0

    def add_card(self, card):
        self.cards = np.append(self.cards, card)
        self.size += 1
        card.place = self
        card.number = self.size - 1
        self.add_card_to_frame(card)
    
    def remove_card(self, cardindex):
        if cardindex >= 0 and cardindex < self.size:
            self.cards[cardindex].place = None
            self.cards[cardindex].number = -999
            self.cards[cardindex].graphic.destroy()
            self.cards = np.delete(self.cards, cardindex)
            self.size -= 1
            for i in range(self.size):
                self.cards[i].number = i
                self.cards[i].redisplay()

    def display(self):
        if self.owner == self.game.friendly_player:
            place_column = 0
            place_row = 1
            style_field = "Friendly.TFrame"
        else:
            place_column = 0
            place_row = 0
            style_field = "Opposing.TFrame"
        self.graphic = ttk.Frame(self.game.frame, borderwidth=5, relief="sunken", style=style_field, width=self.game.hand_width, height=self.game.hand_height)
        self.graphic.grid_propagate(False)
        self.graphic.grid(column=place_column, row=place_row, sticky=(N, S, E, W), columnspan=5, padx=5, pady=5)
        self.graphic.columnconfigure(0, weight=1)
        self.graphic.columnconfigure(1, weight=1)
        self.graphic.columnconfigure(2, weight=1)
        self.graphic.columnconfigure(3, weight=1)
        self.graphic.columnconfigure(4, weight=1)
        self.graphic.rowconfigure(0, weight=1)
        for card in self.cards:
            self.add_card_to_frame(card)

    def add_card_to_frame(self, card):
        card.tkinter_display(self.graphic)
        card.graphic.grid(column=card.number, row=0, padx=5, pady=5, in_=self.graphic)


class Bench:
    def __init__(self, Game, Owner):
        self.game = Game
        self.owner = Owner
        self.cards = np.array([])
        self.size = 0
        self.chose = IntVar()
        self.chose.set(0)

    def add_card(self, card):
        self.cards = np.append(self.cards, card)
        self.size += 1
        card.number = self.size - 1
        card.place = self

    def remove_card(self, cardindex):
        if cardindex >= 0 and cardindex < self.size:
            self.cards[cardindex].place = None
            self.cards[cardindex].number = -999
            self.cards = np.delete(self.cards, cardindex)
            self.size -= 1
            for i in range(self.size):
                self.cards[i].number = i

    def display(self):
        if self.owner == self.game.friendly_player:
            parent_frame = self.game.frame
            place_column = 6
            place_row = 1
            background_bench = "honeydew"
        else:
            parent_frame = self.game.opposing_box.popup
            place_column = 0
            place_row = 0
            background_bench = "mistyrose"
        self.graphic = Frame(parent_frame, borderwidth=5, relief="sunken", background=background_bench, width=self.game.card_width, height=self.game.card_height)
        self.graphic.grid_propagate(False)
        self.graphic.grid_rowconfigure(0, weight=1)
        self.graphic.grid_columnconfigure(0, weight=1)
        self.graphic.grid(column=place_column, row=place_row, sticky=(N, S, E, W), padx=5, pady=5)
        button_text = "Friendly Bench" if self.owner == self.game.friendly_player else "Opposing Bench"
        button_style = "Friendly.TButton" if self.owner == self.game.friendly_player else "Opposing.TButton"
        friendly_bench_button = ttk.Button(self.graphic, text=button_text, style=button_style, command=self.show)
        friendly_bench_button.grid(column=0, row=0, sticky=(N, S, E, W))
        self.graphic.bind('<Enter>', lambda e: friendly_bench_button.configure(text="Click to see"))
        self.graphic.bind('<Leave>', lambda e: friendly_bench_button.configure(text=button_text))

    def show(self, to_choose=False):
        if self.owner == self.game.friendly_player:
            background_bench = "honeydew"
            style_bench = "Friendly.TButton"
        else:
            background_bench = "mistyrose"
            style_bench = "Opposing.TButton"
        self.popup = Toplevel(self.game.root, background=background_bench)
        self.popup.protocol("WM_DELETE_WINDOW", lambda: -999)
        list_of_cards = [f"{card.name} ({card.attack};{card.defense})" for card in self.cards]
        self.list_var = StringVar(value=list_of_cards)
        if list_of_cards == []:
            self.listbox = Listbox(self.popup, height=10, listvariable=self.list_var, background=background_bench)
        else:
            self.listbox = Listbox(self.popup, height=10, listvariable=self.list_var, width=len(max(list_of_cards, key=len)), background=background_bench)
        self.listbox.grid(row=0, column=0)
        if to_choose:
            ok_button = ttk.Button(self.popup, text="OK", command=self.OK_button_effect, style=style_bench)
            ok_button.grid(row=1, column=0)
        else:
            close_button = ttk.Button(self.popup, text="Close", command=self.popup.destroy, style=style_bench)
            close_button.grid(row=1, column=0)
    
    def OK_button_effect(self):
        self.chose.set(1)
        self.chose.set(0)

class Hospital:
    def __init__(self, Game, Owner):
        self.game = Game
        self.owner = Owner
        self.cards = np.array([])
        self.size = 0
        self.chose = IntVar()
        self.chose.set(0)

    def add_card(self, card):
        self.cards = np.append(self.cards, card)
        self.size += 1
        card.number = self.size - 1
        card.place = self
    
    def remove_card(self, cardindex):
        if cardindex >= 0 and cardindex < self.size:
            self.cards[cardindex].place = None
            self.cards[cardindex].number = -999
            self.cards = np.delete(self.cards, cardindex)
            self.size -= 1
            for i in range(self.size):
                self.cards[i].number = i
    
    def display(self):
        if self.owner == self.game.friendly_player:
            parent_frame = self.game.frame
            place_column = 7
            place_row = 1
            background_hospital = "honeydew"
        else:
            parent_frame = self.game.opposing_box.popup
            place_column = 1
            place_row = 0
            background_hospital = "mistyrose"
        self.graphic = Frame(parent_frame, borderwidth=5, relief="sunken", background=background_hospital, width=self.game.card_width, height=self.game.card_height)
        self.graphic.grid_propagate(False)
        self.graphic.grid_rowconfigure(0, weight=1)
        self.graphic.grid_columnconfigure(0, weight=1)
        self.graphic.grid(column=place_column, row=place_row, sticky=(N, S, E, W), padx=5, pady=5)
        button_text = "Friendly Hospital" if self.owner == self.game.friendly_player else "Opposing Hospital"
        button_style = "Friendly.TButton" if self.owner == self.game.friendly_player else "Opposing.TButton"
        hospital_button = ttk.Button(self.graphic, text=button_text, style=button_style, command=self.show)
        hospital_button.grid(column=0, row=0, sticky=(N, S, E, W))
        self.graphic.bind('<Enter>', lambda e: hospital_button.configure(text="Click to see"))
        self.graphic.bind('<Leave>', lambda e: hospital_button.configure(text=button_text))

    def show(self, to_choose=False):
        if self.owner == self.game.friendly_player:
            background_hospital = "honeydew"
            style_hospital = "Friendly.TButton"
        else:
            background_hospital = "mistyrose"
            style_hospital = "Opposing.TButton"
        self.popup = Toplevel(self.game.root, background=background_hospital)
        self.popup.protocol("WM_DELETE_WINDOW", lambda: -999)
        list_of_cards = [f"{card.name} ({card.attack};{card.defense})" for card in self.cards]
        self.list_var = StringVar(value=list_of_cards)
        if list_of_cards == []:
            self.listbox = Listbox(self.popup, height=10, listvariable=self.list_var, background=background_hospital)
        else:
            self.listbox = Listbox(self.popup, height=10, listvariable=self.list_var, width=len(max(list_of_cards, key=len)), background=background_hospital)
        self.listbox.grid(row=0, column=0)
        if to_choose:
            ok_button = ttk.Button(self.popup, text="OK", command=self.OK_button_effect, style=style_hospital)
            ok_button.grid(row=1, column=0)
        else:
            close_button = ttk.Button(self.popup, text="Close", command=self.popup.destroy, style=style_hospital)
            close_button.grid(row=1, column=0)

    def OK_button_effect(self):
        self.chose.set(1)
        self.chose.set(0)

class Exiled:
    def __init__(self, Game, Owner):
        self.game = Game
        self.owner = Owner
        self.cards = np.array([])
        self.size = 0
        self.chose = IntVar()
        self.chose.set(0)
    
    def add_card(self, card):
        self.cards = np.append(self.cards, card)
        self.size += 1
        card.number = self.size - 1
        card.place = self

    def remove_card(self, cardindex):
        if cardindex >= 0 and cardindex < self.size:
            self.cards[cardindex].place = None
            self.cards[cardindex].number = -999
            self.cards = np.delete(self.cards, cardindex)
            self.size -= 1
            for i in range(self.size):
                self.cards[i].number = i

    def display(self):
        if self.owner == self.game.friendly_player:
            parent_frame = self.game.frame
            place_column = 7
            place_row = 2
            style_chosen = "Exiled.TFrame"
        if self.owner == self.game.opposing_player:
            parent_frame = self.game.opposing_box.popup
            place_column = 2
            place_row = 0
            style_chosen = "Opposing.TFrame"
        self.graphic = ttk.Frame(parent_frame, borderwidth=5, relief="sunken", style=style_chosen, width=self.game.card_width, height=self.game.card_height)
        self.graphic.grid_propagate(False)
        self.graphic.grid_rowconfigure(0, weight=1)
        self.graphic.grid_columnconfigure(0, weight=1)
        self.graphic.grid(column=place_column, row=place_row, sticky=(N, S, E, W), padx=5, pady=5)
        button_text = "Friendly Exile" if self.owner == self.game.friendly_player else "Opposing Exile"
        button_style = "Exile.TButton" if self.owner == self.game.friendly_player else "Opposing.TButton"
        exiled_button = ttk.Button(self.graphic, text=button_text, style=button_style, command=self.show)
        exiled_button.grid(column=0, row=0, sticky=(N, S, E, W))
        self.graphic.bind('<Enter>', lambda e: exiled_button.configure(text="Click to see"))
        self.graphic.bind('<Leave>', lambda e: exiled_button.configure(text=button_text))

    def show(self, to_choose=False):
        if self.owner == self.game.friendly_player:
            background_exiled = "skyblue"
            style_exiled = "Exile.TButton"
        else:
            background_exiled = "mistyrose"
            style_exiled = "Opposing.TButton"
        self.popup = Toplevel(self.game.root, background=background_exiled)
        self.popup.protocol("WM_DELETE_WINDOW", lambda: -999)
        list_of_cards = [card.name for card in self.cards]
        self.list_var = StringVar(value=list_of_cards)
        if list_of_cards == []:
            self.listbox = Listbox(self.popup, height=10, listvariable=self.list_var, background=background_exiled)
        else:
            self.listbox = Listbox(self.popup, height=10, listvariable=self.list_var, width=len(max(list_of_cards, key=len)), background=background_exiled)
        self.listbox.grid(row=0, column=0)
        if to_choose:
            ok_button = ttk.Button(self.popup, text="OK", command=self.OK_button_effect, style=style_exiled)
            ok_button.grid(row=1, column=0)
        else:
            close_button = ttk.Button(self.popup, text="Close", command=self.popup.destroy, style=style_exiled)
            close_button.grid(row=1, column=0)
    
    def OK_button_effect(self):
        self.chose.set(1)
        self.chose.set(0)

class Info:
    def __init__(self, Game):
        self.game = Game
        self.P1_score = 0
        self.P1_display_score = IntVar()
        self.P1_display_score.set(0)
        self.P2_score = 0
        self.P2_display_score = IntVar()
        self.P2_display_score.set(0)
        self.P1_thinking = [1, 1]
        self.P1_display_thinking = StringVar()
        self.P1_display_thinking.set("{}/{}".format(self.P1_thinking[0], self.P1_thinking[1]))
        self.P2_thinking = [1, 1]
        self.P2_display_thinking = StringVar()
        self.P2_display_thinking.set("{}/{}".format(self.P1_thinking[0], self.P1_thinking[1]))
        self.turn = 1
        self.display_turn = StringVar()
        self.display_turn.set("T{} {}".format(self.turn, self.game.friendly_player))

    def change_thinking_to(self, player, value, diff = False):
        if player == "P1":
            if diff:
                self.P1_thinking[0] += value
            else:
                self.P1_thinking[0] = value
            self.P1_display_thinking.set("{}/{}".format(self.P1_thinking[0], self.P1_thinking[1]))
        else:
            if diff:
                self.P2_thinking[0] += value
            else:
                self.P2_thinking[0] = value
            self.P2_display_thinking.set("{}/{}".format(self.P2_thinking[0], self.P2_thinking[1]))

    def update_instructions(self, new_instructions):
        self.text_instructions['state'] = 'normal'
        self.text_instructions.delete(1.0, END)
        self.text_instructions.insert(END, new_instructions)
        self.text_instructions.tag_add("center", 1.0, END)
        self.text_instructions['state'] = 'disabled'

    def display(self):
        self.graphic = Frame(self.game.frame, borderwidth=5, relief="sunken", background="khaki", width=self.game.card_width, height=self.game.card_height)
        self.graphic.grid_propagate(False)
        self.graphic.grid_rowconfigure(0, weight=1)
        self.graphic.grid_rowconfigure(1, weight=1)
        self.graphic.grid_columnconfigure(0, weight=1)
        self.graphic.grid(column=7, row=0, padx=5, pady=5)
        self.general_info_button = ttk.Button(self.graphic, text="End turn", style="General.TButton", command=self.info_button_effect)
        self.general_info_button.grid(column=0, row=0, sticky=(N, S, E, W), columnspan=2)
        self.text_instructions = Text(self.graphic, background="khaki", height=5, width=40, wrap="word", font=("Arial", 15), padx=5, pady=5)
        self.text_instructions.tag_configure("center", justify='center')
        self.text_instructions.tag_add("center", 1.0, END)
        self.text_instructions.insert(1.0, "Try to play a card")
        self.text_instructions['state'] = 'disabled'
        self.text_instructions.grid(column=0, row=1, columnspan=2)
        text_friendly_score = self.P1_display_score if "P1" == self.game.friendly_player else self.P2_display_score
        friendly_score = ttk.Label(self.graphic, textvariable=text_friendly_score, style="FriendlyScore.TLabel", padding=20)
        friendly_score.grid(column=0, row=2, sticky=(W))
        text_opposing_score = self.P2_display_score if "P1" == self.game.friendly_player else self.P1_display_score
        opposing_score = ttk.Label(self.graphic, textvariable=text_opposing_score, style="OpposingScore.TLabel", padding=20)
        opposing_score.grid(column=1, row=2, sticky=(E))
        text_friendly_thinkink = self.P1_display_thinking if "P1" == self.game.friendly_player else self.P2_display_thinking
        friendly_thinkink = ttk.Label(self.graphic, textvariable=text_friendly_thinkink, style="Thinking.TLabel")
        friendly_thinkink.grid(column=0, row=3)
        turn_number = ttk.Label(self.graphic, textvariable=self.display_turn, style="Thinking.TLabel")
        turn_number.grid(column=1, row=3)

    def confirm_end_turn(self):
        self.popup = Toplevel(self.game.root, width=self.game.screen_width, height=self.game.screen_height)
        self.popup.protocol("WM_DELETE_WINDOW", lambda: -999)
        self.popup.title("End Turn Confirmation")
        self.popup.grid_propagate(False)
        # self.popup.geometry(f"{self.game.screen_width//4}x{self.game.screen_height//6}+{self.game.screen_width//3}+{self.game.screen_height//3}")
        self.popup.configure(bg="khaki")
        
        message_label = ttk.Label(self.popup, text="Are you sure you want to end your turn?", style="End.TLabel", background="khaki")
        message_label.grid(row=0, column=0, columnspan=2, padx=10, pady=10)
        
        end_button = ttk.Button(self.popup, text="End Turn", command=self.end_button_effect, style="End.TButton")
        end_button.grid(row=1, column=0, padx=300, pady=300, sticky=(N, S, E, W))
        
        cancel_button = ttk.Button(self.popup, text="Cancel", command=self.popup.destroy, style="End.TButton")
        cancel_button.grid(row=1, column=1, padx=300, pady=300, sticky=(N, S, E, W))
        
        for i in range(2):
            self.popup.grid_columnconfigure(i, weight=1)
        self.popup.grid_rowconfigure(1, weight=1)

    def end_button_effect(self):
        self.game.end_turn()

    def info_button_effect(self):
        if self.game.state == state.base:
            self.confirm_end_turn()
        elif (self.game.state == state.playing) and (self.game.no_cancel == False):
            for card in self.game.friendly_hand.cards:
                if not card.__class__.__name__ == "Tactic":
                    card.attack_button.state(["disabled"])
                    card.defense_button.state(["disabled"])
            self.game.state = state.base
            base_sentence(self.game)
            self.general_info_button.configure(text="End turn")
        elif (self.game.state == state.targeting) and (self.game.no_cancel == False):
            self.game.indicator_target.set(1)
            self.game.indicator_target.set(0)

class Opposing_box:
    def __init__(self, Game):
        self.game = Game
    
    def display(self):
        self.graphic = Frame(self.game.frame, borderwidth=5, relief="sunken", background="mistyrose", width=self.game.card_width, height=self.game.card_height)
        self.graphic.grid_propagate(False)
        self.graphic.grid_rowconfigure(0, weight=1)
        self.graphic.grid_columnconfigure(0, weight=1)
        self.graphic.grid(column=6, row=0, sticky=(N, S, E, W), padx=5, pady=5)
        opposing_info_button = ttk.Button(self.graphic, text="Opposing Team Infos", style="Opposing.TButton", command=self.show)
        opposing_info_button.grid(column=0, row=0, sticky=(N, S, E, W))
        self.graphic.bind('<Enter>', lambda e: opposing_info_button.configure(text="Click to see"))
        self.graphic.bind('<Leave>', lambda e: opposing_info_button.configure(text="Opposing Team Infos"))

    def show(self):
        self.popup = Toplevel(self.game.root)
        self.popup.protocol("WM_DELETE_WINDOW", lambda: -999)
        self.popup.title("Opposing Team Infos")
        self.popup.configure(bg="lightcoral")
        self.game.opposing_bench.display()
        self.game.opposing_hospital.display()
        self.game.opposing_exiled.display()
        self.game.opposing_deck.display()
        close_button = ttk.Button(self.popup, text="Close", command=self.popup.destroy)
        close_button.grid(row=1, column=0, columnspan=4)

class Game:
    def __init__(self, root, frame, deck_P1, deck_P2, name_deck_P1, name_deck_P2):
        self.screen_width, self.screen_height, self.x_offset, self.y_offset = get_curr_screen_geometry()
        self.card_width = 150/1536*self.screen_width
        self.card_height = 220/864*self.screen_height
        self.hand_width = 1150/1536*self.screen_width
        self.hand_height = 240/864*self.screen_height
        self.deck_selection = False
        self.root = root
        self.frame = frame
        self.card_holder = []
        self.card_holder_index = 0
        self.friendly_player = "P1"
        self.opposing_player = "P2"
        self.P1_deck = name_deck_P1
        self.P2_deck = name_deck_P2
        self.friendly_deck = Deck(self, self.friendly_player)
        self.friendly_deck.display()
        self.opposing_deck = Deck(self, self.opposing_player)
        self.friendly_hand = Hand(self, self.friendly_player)
        self.friendly_hand.display()
        self.opposing_hand = Hand(self, self.opposing_player)
        self.friendly_field = Field(self, self.friendly_player)
        self.friendly_field.display()
        self.opposing_field = Field(self, self.opposing_player)
        self.opposing_field.display()
        self.friendly_bench = Bench(self, self.friendly_player)
        self.friendly_bench.display()
        self.opposing_bench = Bench(self, self.opposing_player)
        self.friendly_hospital = Hospital(self, self.friendly_player)
        self.friendly_hospital.display()
        self.opposing_hospital = Hospital(self, self.opposing_player)
        self.friendly_exiled = Exiled(self, self.friendly_player)
        self.friendly_exiled.display()
        self.opposing_exiled = Exiled(self, self.opposing_player)
        self.info = Info(self)
        self.info.display()
        self.opposing_box = Opposing_box(self)
        self.opposing_box.display()
        self.state = state.base
        self.bin = ttk.Frame(self.frame)
        self.n_cards_played_this_turn = 0
        self.no_cancel = False
        self.force_random = False
        self.first_playing = True
        self.last_chance = False
        self.card_last_chance_P1 = None
        self.card_last_chance_P2 = None
        self.advanced_thinking_P1 = 0
        self.advanced_thinking_P2 = 0
        self.bonus_thinking_P1 = 0
        self.bonus_thinking_P2 = 0
        self.changed_pos_free = False
        self.two_goals_P1 = False
        self.two_goals_P2 = False
        self.only_highest_attack = False
        self.target = None
        self.indicator_target = IntVar()
        self.indicator_target.set(0)
        for card in deck_P1:
            self.add_card_in_holder(card, self.friendly_player)
            self.friendly_deck.add_card(card)
        for card in deck_P2:
            self.add_card_in_holder(card, self.opposing_player)
            self.opposing_deck.add_card(card)
        self.friendly_deck.shuffle()
        self.opposing_deck.shuffle()
        for n in range(3):
            self.friendly_deck.draw()
            self.opposing_deck.draw()
        self.mulligan()
        self.switch_display()
        self.mulligan()
        self.switch_display()
        self.friendly_deck.draw()

    def mulligan(self):
        done = False
        to_mulligan = []
        self.info.general_info_button.configure(text="End mulligan")
        random_cards = random.sample(list(self.opposing_deck.cards), 7)
        for card in random_cards:
            card.move_to(self.opposing_field)
        while not done:
            target_card = until_target_in(self, [self.friendly_hand], self.friendly_player, "Mulligan", button_message="Mulligan")
            if target_card != None:
                if not target_card in to_mulligan:
                    target_card.change_position(pos.highlighted)
                    to_mulligan.append(target_card)
                else:
                    target_card.change_position(pos.none)
                    to_mulligan.remove(target_card)
            else:
                done = True
        n_mulligan = len(to_mulligan)
        for card in to_mulligan:
            card.change_position(pos.none)
            card.move_to(self.friendly_deck)
        self.friendly_deck.shuffle()
        for n in range(n_mulligan):
            self.friendly_deck.draw()
        for card in self.opposing_field.cards:
            card.move_to(self.opposing_deck)
        self.opposing_deck.shuffle()
        print("End of mulligan")
        base_sentence(self)
        self.info.general_info_button.configure(text="End turn")

    def add_card_in_holder(self, card, owner):
        card.owner = owner
        self.card_holder.append(card)
        card.add_to_game(self)
        card.holder_number = self.card_holder_index
        self.card_holder_index += 1
        card.tkinter_display(self.bin)
        card.graphic.grid_forget()

    def switch_display(self):
        self.friendly_player, self.opposing_player = self.opposing_player, self.friendly_player
        self.friendly_deck, self.opposing_deck = self.opposing_deck, self.friendly_deck
        self.friendly_deck.display()
        self.friendly_hand, self.opposing_hand = self.opposing_hand, self.friendly_hand
        self.friendly_hand.display()
        self.friendly_field, self.opposing_field = self.opposing_field, self.friendly_field
        self.friendly_field.display()
        self.opposing_field.display()
        self.friendly_bench, self.opposing_bench = self.opposing_bench, self.friendly_bench
        self.friendly_bench.display()
        self.friendly_hospital, self.opposing_hospital = self.opposing_hospital, self.friendly_hospital
        self.friendly_hospital.display()
        self.friendly_exiled, self.opposing_exiled = self.opposing_exiled, self.friendly_exiled
        self.friendly_exiled.display()
        self.info.P1_display_thinking.set("{}/{}".format(self.info.P1_thinking[0], self.info.P1_thinking[1]))
        self.info.P2_display_thinking.set("{}/{}".format(self.info.P2_thinking[0], self.info.P2_thinking[1]))
        self.info.display()
        self.opposing_box.display()
        print("New friendly player is", self.friendly_player)

    def switch_display_silent(self):
        self.friendly_player, self.opposing_player = self.opposing_player, self.friendly_player
        self.friendly_deck, self.opposing_deck = self.opposing_deck, self.friendly_deck
        self.friendly_hand, self.opposing_hand = self.opposing_hand, self.friendly_hand
        self.friendly_field, self.opposing_field = self.opposing_field, self.friendly_field
        self.friendly_bench, self.opposing_bench = self.opposing_bench, self.friendly_bench
        self.friendly_hospital, self.opposing_hospital = self.opposing_hospital, self.friendly_hospital
        self.friendly_exiled, self.opposing_exiled = self.opposing_exiled, self.friendly_exiled
        self.info.P1_display_thinking.set("{}/{}".format(self.info.P1_thinking[0], self.info.P1_thinking[1]))
        self.info.P2_display_thinking.set("{}/{}".format(self.info.P2_thinking[0], self.info.P2_thinking[1]))
        print("New friendly player is", self.friendly_player, "(silent)")

    def end_turn(self):
        self.force_random = True
        if not self.last_chance:
            for card in self.friendly_field.cards:
                if card in self.friendly_field.cards:
                    card.effect(step.end_turn, card, self)
            for card in self.friendly_field.cards:
                card.attack_button.state(["disabled"])
                card.defense_button.state(["disabled"])
        self.force_random = False
        self.n_cards_played_this_turn = 0
        self.changed_pos_free = False
        if (self.first_playing) & (not self.last_chance):
            self.switch_display()
            self.first_playing = False
            if self.friendly_deck.size > 0:
                self.friendly_deck.draw()
            else:
                self.remove_goal(self.friendly_player)
            for card in self.friendly_field.cards:
                if card.position == pos.attack:
                    card.tired = False
                    card.attack_button.state(["!disabled"])
                if card.position == pos.defense:
                    card.tired = False
                    card.defense_button.state(["!disabled"])
            for card in self.friendly_field.cards:
                if card in self.friendly_field.cards:
                    card.effect(step.start_turn, card, self)
            self.info.display_turn.set("T{} {}".format(self.info.turn, self.friendly_player))
        elif (not self.first_playing) and (not self.last_chance):
            opponent_thinking = self.info.P2_thinking[0] if self.friendly_player == "P1" else self.info.P1_thinking[0]
            opponent_has_LC = len([card for card in self.opposing_hand.cards if (key.last_chance in card.keywords) & (card.cost <= opponent_thinking + int(self.info.turn/2))]) > 0
            if opponent_has_LC:
                print("Opponent has last chance")
                self.switch_display()
            self.last_chance = True
            self.first_playing = True
            self.info.display_turn.set("T{} {} LC".format(self.info.turn, self.friendly_player))
            base_sentence(self)
            self.info.general_info_button.configure(text="End last chance")
            if not opponent_has_LC:
                print("No last chance for opponent")
                self.switch_display_silent()
                self.end_turn()
        elif (self.first_playing) & (self.last_chance):
            opponent_thinking = self.info.P2_thinking[0] if self.friendly_player == "P1" else self.info.P1_thinking[0]
            opponent_has_LC = len([card for card in self.opposing_hand.cards if (key.last_chance in card.keywords) & (card.cost <= opponent_thinking + int(self.info.turn/2))]) > 0
            if opponent_has_LC:
                print("Opponent has last chance")
                self.switch_display()
            self.first_playing = False
            self.info.display_turn.set("T{} {} LC".format(self.info.turn, self.friendly_player))
            base_sentence(self)
            self.info.general_info_button.configure(text="End last chance")
            if not opponent_has_LC:
                print("No last chance for opponent")
                self.switch_display_silent()
                self.end_turn()
        elif (not self.first_playing) and (self.last_chance):
            self.no_cancel = True
            if self.friendly_player == "P2":
                if not self.card_last_chance_P1 == None:
                    print("Playing last chance P1")
                    self.switch_display()
                    self.info.popup.destroy()
                    if self.card_last_chance_P1.__class__.__name__ == "Tactic" or self.card_last_chance_P1.__class__.__name__ == "Gear":
                        position_to_play = pos.none
                    else:
                        if self.card_last_chance_P1.attack > self.card_last_chance_P1.defense:
                            position_to_play = pos.attack
                        else:
                            position_to_play = pos.defense
                    self.card_last_chance_P1.play_effect(position_to_play)
                    card_step = step.tactic_played if self.card_last_chance_P1.__class__.__name__ == "Tactic" else (step.gear_played if self.card_last_chance_P1.__class__.__name__ == "Gear" else step.player_played)
                    for card in self.friendly_field.cards:
                        if card in self.friendly_field.cards:
                            card.effect(card_step, card, self)
                    self.info.confirm_end_turn()
                else:
                    print("Passing last chance P1")
                    self.switch_display_silent()
                if not self.card_last_chance_P2 == None:
                    print("Playing last chance P2")
                    self.switch_display()
                    self.info.popup.destroy()
                    if self.card_last_chance_P2.__class__.__name__ == "Tactic" or self.card_last_chance_P2.__class__.__name__ == "Gear":
                        position_to_play = pos.none
                    else:
                        if self.card_last_chance_P2.attack > self.card_last_chance_P2.defense:
                            position_to_play = pos.attack
                        else:
                            position_to_play = pos.defense
                    self.card_last_chance_P2.play_effect(position_to_play)
                    card_step = step.tactic_played if self.card_last_chance_P2.__class__.__name__ == "Tactic" else (step.gear_played if self.card_last_chance_P2.__class__.__name__ == "Gear" else step.player_played)
                    for card in self.friendly_field.cards:
                        if card in self.friendly_field.cards:
                            card.effect(card_step, card, self)
                    self.info.confirm_end_turn()
                else:
                    print("Passing last chance P2")
                    self.switch_display()
            else:
                if not self.card_last_chance_P2 == None:
                    print("Playing last chance P2")
                    self.switch_display()
                    self.info.popup.destroy()
                    if self.card_last_chance_P2.__class__.__name__ == "Tactic" or self.card_last_chance_P2.__class__.__name__ == "Gear":
                        position_to_play = pos.none
                    else:
                        if self.card_last_chance_P2.attack > self.card_last_chance_P2.defense:
                            position_to_play = pos.attack
                        else:
                            position_to_play = pos.defense
                    self.card_last_chance_P2.play_effect(position_to_play)
                    card_step = step.tactic_played if self.card_last_chance_P2.__class__.__name__ == "Tactic" else (step.gear_played if self.card_last_chance_P2.__class__.__name__ == "Gear" else step.card_played)
                    for card in self.friendly_field.cards:
                        if card in self.friendly_field.cards:
                            card.effect(card_step, card, self)
                    self.info.confirm_end_turn()
                else:
                    print("Passing last chance P2")
                    self.switch_display_silent()
                if not self.card_last_chance_P1 == None:
                    self.switch_display()
                    self.info.popup.destroy()
                    if self.card_last_chance_P1.__class__.__name__ == "Tactic" or self.card_last_chance_P1.__class__.__name__ == "Gear":
                        position_to_play = pos.none
                    else:
                        if self.card_last_chance_P1.attack > self.card_last_chance_P1.defense:
                            position_to_play = pos.attack
                        else:
                            position_to_play = pos.defense
                    self.card_last_chance_P1.play_effect(position_to_play)
                    card_step = step.tactic_played if self.card_last_chance_P1.__class__.__name__ == "Tactic" else (step.gear_played if self.card_last_chance_P1.__class__.__name__ == "Gear" else step.card_played)
                    for card in self.friendly_field.cards:
                        if card in self.friendly_field.cards:
                            card.effect(card_step, card, self)
                    self.info.confirm_end_turn()
                else:
                    print("Passing last chance P1")
                    self.switch_display()
            self.no_cancel = False
            self.last_chance = False
            self.first_playing = True
            print("End of turn", self.info.turn, "(",self.info.P1_score, self.info.P2_score, ")")
            self.info.turn += 1
            self.info.display_turn.set("T{} {}".format(self.info.turn, self.friendly_player))
            self.info.P1_thinking[1] = self.info.turn + self.bonus_thinking_P1        
            self.info.P2_thinking[1] = self.info.turn + self.bonus_thinking_P2
            self.info.change_thinking_to("P1", self.info.turn + self.bonus_thinking_P1 - self.advanced_thinking_P1)
            self.info.change_thinking_to("P2", self.info.turn + self.bonus_thinking_P2 - self.advanced_thinking_P2)
            self.card_last_chance_P1 = None
            self.card_last_chance_P2 = None
            self.advanced_thinking_P1 = 0
            self.advanced_thinking_P2 = 0
            if self.friendly_player == "P1":
                total_attack_P1 = sum([card.attack for card in self.friendly_field.cards if card.position == pos.attack])
                total_attack_P2 = sum([card.attack for card in self.opposing_field.cards if card.position == pos.attack])
                total_defense_P1 = sum([card.defense for card in self.friendly_field.cards if card.position == pos.defense])
                total_defense_P2 = sum([card.defense for card in self.opposing_field.cards if card.position == pos.defense])
            else:
                total_attack_P1 = sum([card.attack for card in self.opposing_field.cards if card.position == pos.attack])
                total_attack_P2 = sum([card.attack for card in self.friendly_field.cards if card.position == pos.attack])
                total_defense_P1 = sum([card.defense for card in self.opposing_field.cards if card.position == pos.defense])
                total_defense_P2 = sum([card.defense for card in self.friendly_field.cards if card.position == pos.defense])
            print("Total attack P1:", total_attack_P1)
            print("Total attack P2:", total_attack_P2)
            print("Total defense P1:", total_defense_P1)
            print("Total defense P2:", total_defense_P2)
            if self.info.turn - 1 > 1:
                if total_attack_P1 > total_defense_P2 and (not ((total_attack_P2 > total_attack_P1) & self.only_highest_attack)):
                    self.score_goal("P1")
                if total_attack_P2 > total_defense_P1  and (not ((total_attack_P1 > total_attack_P2) & self.only_highest_attack)):
                    self.score_goal("P2")
            self.force_random = True
            for card in self.opposing_field.cards:
                if card in self.opposing_field.cards:
                    card.effect(step.end_round, card, self)
            for card in self.friendly_field.cards:
                if card in self.friendly_field.cards:
                    card.effect(step.end_round, card, self)
            self.force_random = False
            if self.info.P1_score >= self.info.P2_score + 3:
                self.winning_screen("P1")
            elif self.info.P2_score >= self.info.P1_score + 3:
                self.winning_screen("P2")
            elif self.info.turn > 10:
                if self.info.P1_score > self.info.P2_score:
                    self.winning_screen("P1")
                elif self.info.P2_score > self.info.P1_score:
                    self.winning_screen("P2")
                else:
                    self.tie_screen()
            self.only_highest_attack = False
            self.two_goals_P1 = False
            self.two_goals_P2 = False
            base_sentence(self)
            self.info.general_info_button.configure(text="End turn")
            no_leaving_bench = (len([card for card in self.opposing_field.cards if key.no_leaving_bench in card.all_keywords()]) > 0) & (len([card for card in self.friendly_field.cards if key.no_leaving_bench in card.all_keywords()]) > 0)
            if not no_leaving_bench:
                for n in range(5 - self.opposing_field.size):
                    if self.opposing_bench.size > 0:
                        card = self.opposing_bench.cards[0]
                        if card.attack > card.defense:
                            card.position = pos.attack
                        else:
                            card.position = pos.defense
                        card.move_to(self.opposing_field)
                for n in range(5 - self.friendly_field.size):
                    if self.friendly_bench.size > 0:
                        card = self.friendly_bench.cards[0]
                        if card.attack > card.defense:
                            card.position = pos.attack
                        else:
                            card.position = pos.defense
                        card.move_to(self.friendly_field)
            if self.friendly_deck.size > 0:
                self.friendly_deck.draw()
            else:
                if self.friendly_player == "P2":
                    if self.info.P2_score > 0:
                        self.info.P2_score -= 1
                        self.info.P2_display_score.set(self.info.P2_score)
                else:
                    if self.info.P1_score > 0:
                        self.info.P1_score -= 1
                        self.info.P1_display_score.set(self.info.P1_score)
            self.force_random = True
            for card in self.friendly_field.cards:
                if card.position == pos.attack:
                    card.tired = False
                    card.attack_button.state(["!disabled"])
                if card.position == pos.defense:
                    card.tired = False
                    card.defense_button.state(["!disabled"])
                card.effect(step.start_turn, card, self)
            self.force_random = False
        self.info.popup.destroy()

    def winning_screen(self, player):
        self.popup = Toplevel(self.root)
        self.popup.protocol("WM_DELETE_WINDOW", lambda: -999)
        self.popup.title("Game Over")
        self.popup.geometry(f"{self.screen_width}x{self.screen_height}+{self.x_offset}+{self.y_offset}")
        self.popup.configure(bg="khaki")
        win_label = ttk.Label(self.popup, text="{} Wins!".format(player), style="End.TLabel")
        win_label.pack(expand=True)
        ok_button = ttk.Button(self.popup, text="OK", command=self.end_game, style="General.TButton")
        ok_button.pack(pady=20)
        self.save_game_result(player)

    def tie_screen(self):
        self.popup = Toplevel(self.root)
        self.popup.protocol("WM_DELETE_WINDOW", lambda: -999)
        self.popup.title("Game Over")
        self.popup.geometry(f"{self.screen_width}x{self.screen_height}+{self.x_offset}+{self.y_offset}")
        self.popup.configure(bg="khaki")
        win_label = ttk.Label(self.popup, text="It's a tie!", style="End.TLabel")
        win_label.pack(expand=True)
        ok_button = ttk.Button(self.popup, text="OK", command=self.end_game, style="End.TButton")
        ok_button.pack(pady=20)
        self.save_game_result("Tie")

    def end_game(self):
        self.popup.destroy()
        self.root.destroy()
        
    def score_goal(self, player):
        player_field = self.friendly_field if player == self.friendly_player else self.opposing_field
        other_field = self.friendly_field if player == self.opposing_player else self.opposing_field
        no_goals = (len([card for card in other_field.cards if key.no_opposing_goals in card.all_keywords()]) > 0)
        two_goals = self.two_goals_P1 if player == "P1" else self.two_goals_P2
        if not no_goals:
            if not two_goals:
                print("Goal for {}".format(player))
                if player == "P1":
                    self.info.P1_score += 1
                    self.info.P1_display_score.set(self.info.P1_score)
                else:
                    self.info.P2_score += 1
                    self.info.P2_display_score.set(self.info.P2_score)
            else:
                print("Two goals for {}".format(player))
                if player == "P1":
                    self.info.P1_score += 2
                    self.info.P1_display_score.set(self.info.P1_score)
                else:
                    self.info.P2_score += 2
                    self.info.P2_display_score.set(self.info.P2_score)
            for card in player_field.cards:
                card.effect(step.goal_scored, card, self)
                
    def remove_goal(self, player):
        if player == "P2":
            if self.info.P2_score > 0:
                self.info.P2_score -= 1
                self.info.P2_display_score.set(self.info.P2_score)
        else:
            if self.info.P1_score > 0:
                self.info.P1_score -= 1
                self.info.P1_display_score.set(self.info.P1_score)

    def save_game_result(self, winner):
        result = {
            "deck_P1": self.P1_deck,
            "deck_P2": self.P2_deck,
            "winner": winner
        }
        try:
            with open("/home/henderson/Documents/GOAL_Card_Game/game_results.json", "r") as file:
                results = json.load(file)
        except FileNotFoundError:
            results = []
        
        results.append(result)
        
        with open("/home/henderson/Documents/GOAL_Card_Game/game_results.json", "w") as file:
            json.dump(results, file)