from card_tools import *
import numpy as np
from tkinter import *
from tkinter import ttk

class Card:
    def __init__(self, Identity, Name, Rarity, Cost, Description, Keywords, Position=pos.none):
        self.ID = Identity
        self.name = Name
        self.rare = Rarity
        self.cost = IntVar(value=Cost)
        self.init_cost = Cost
        self.descript = Description
        self.init_descript = Description
        self.position = Position
        self.graphic = None
        self.number = -999
        self.place = None
        self.holder_number = -999
        self.keywords = Keywords
        self.init_keywords = Keywords
        self.owner = None
        self.animation = None
        self.time_animation = 0

    def __str__(self):
        return self.name

    def add_to_game(self, game):
        self.game = game

    def move_to(self, new_place):
        if not self.place == None:
            self.place.remove_card(self.number)
        new_place.add_card(self)
        self.place = new_place

    def redisplay(self):
        master = self.graphic.master
        self.graphic.destroy()
        self.tkinter_display(master)
        self.graphic.grid(column=self.number, row=0, padx=5, pady=5)

    def action_effect(self):
        return None
    
    def play_effect(self, position=pos.none):
        return None
    
    def tkinter_display_base(self, frame):
        self.graphic = Frame(frame, bg=dict_pos_color[self.position], width=self.game.card_width, height=self.game.card_height)
        background_inner = dict_ID_color[self.ID]
        self.graphic.grid_propagate(False)
        self.graphic.grid_rowconfigure(0, weight=1)
        self.graphic.grid_columnconfigure(0, weight=1)
        self.inner_card = Frame(self.graphic, background=background_inner)
        self.inner_card.grid_rowconfigure(2, weight=1)
        self.inner_card.grid_columnconfigure(0, weight=5)
        self.inner_card.grid_columnconfigure(1, weight=1)
        self.inner_card.grid(column=0, row=0, padx=10, pady=10, sticky=(N, S, E, W))
        self.inner_card.bind("<Button-1>", lambda e: self.action_effect())
        self.name_wdg = Label(self.inner_card, text=self.name, background=dict_ID_color[self.ID], font=("Arial", 9, "bold"), foreground=dict_rare_color[self.rare])
        self.name_wdg.grid(column=0, row=0, sticky=(W))
        self.name_wdg.bind("<Button-1>", lambda e: self.action_effect())
        self.cost_wdg = Label(self.inner_card, textvariable=self.cost, background=dict_ID_color[self.ID], font=("Arial", 10), foreground="darkblue")
        self.cost_wdg.grid(column=1, row=0, sticky=(E))
        self.cost_wdg.bind("<Button-1>", lambda e: self.action_effect())
        self.type_wdg = Label(self.inner_card, text=self.type, background=dict_ID_color[self.ID], font=("Arial", 8, "bold"), anchor="center", foreground=dict_type_color[self.type])
        self.type_wdg.grid(column=0, row=1, columnspan=2)
        self.type_wdg.bind("<Button-1>", lambda e: self.action_effect())
        self.description_wdg = Text(self.inner_card, background=dict_ID_color[self.ID], height=80, width=80, wrap="word", font=("Arial", 10))
        self.description_wdg.insert(1.0, self.descript)
        apply_bold_to_all_words(self.description_wdg)
        self.description_wdg['state'] = 'disabled'
        self.description_wdg.grid(column=0, row=2, columnspan=2)
        self.description_wdg.bind("<Button-1>", lambda e: self.action_effect())
        return self.graphic
    
    def tkinter_display(self, frame):
        self.tkinter_display_base(frame)
    
    def change_position(self, new_position):
        self.position = new_position
        self.graphic.configure(bg=dict_pos_color[new_position])

class Player(Card):
    def __init__(self, Identity, Name, Rarity, Cost, ATK, DEF, Description, Effect, Keywords, Position=pos.none):
        super().__init__(Identity, Name, Rarity, Cost, Description, Keywords, Position)
        self.effect = Effect
        self.init_effect = Effect
        self.attack = IntVar(value=ATK)
        self.defense = IntVar(value=DEF)
        self.init_attack = ATK
        self.init_defense = DEF
        self.init_cost = Cost
        self.tired = True
        self.gear = None
        self.type = "PLAYER"
    
    def all_keywords(self):
        if self.gear == None:
            return self.keywords
        else:
            return self.keywords + self.gear.keywords

    def give_stats(self, attack_number, defense_number):
        self.attack.set(self.attack.get() + attack_number)
        self.defense.set(self.defense.get() + defense_number)
        if self.attack.get() < 0:
            self.attack.set(0)
            if (self.defense.get() > 0) and (key.change_pos_if_injured in self.all_keywords()):
                self.change_position(pos.defense)
        if self.defense.get() < 0:
            self.defense.set(0)
            if (self.attack.get() > 0) and (key.change_pos_if_injured in self.all_keywords()):
                self.change_position(pos.attack)
        if (attack_number < 0) or (defense_number < 0):
            self.effect(step.lost_stat, self, self.game)

    def give_position_stat(self, number):
        if self.position == pos.attack:
            self.give_stats(number, 0)
        if self.position == pos.defense:
            self.give_stats(0, number)

    def get_position_stat(self):
        if self.position == pos.attack:
            return self.attack.get()
        if self.position == pos.defense:
            return self.defense.get()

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
            return self.defense.get() <= 0
        elif self.position == pos.attack:
            return self.attack.get() <= 0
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
        self.special_position_change()
    
    def special_position_change(self):
        self.tired = True
        self.game.changed_pos_free = True
        if (self.position == pos.attack) and not (key.stuck_attack in self.all_keywords()):
            self.change_position(pos.defense)
        elif (self.position == pos.defense) and not (key.stuck_defense in self.all_keywords()):
            self.change_position(pos.attack)
        self.game.info.popup.destroy()

    def action_effect(self):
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
        elif (self.place == self.game.friendly_hand) & (self.cost.get() <= thinking) & (self.game.state == state.base) & (not self.game.last_chance):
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
        elif (self.place == self.game.friendly_hand) & (self.game.state == state.base) & (self.game.last_chance) & (self.cost.get() <= thinking + int(self.game.info.turn/2)) & (key.last_chance in self.keywords):
            if self.owner == "P1":
                if self.game.card_last_chance_P1 == None:
                    self.change_position(pos.highlighted)
                    self.game.card_last_chance_P1 = self
                    self.game.advanced_thinking_P1 = max(self.cost.get() - thinking, 0)
                elif self.game.card_last_chance_P1 == self:
                    self.game.card_last_chance_P1.change_position(pos.none)
                    self.game.card_last_chance_P1 = None
                    self.game.advanced_thinking_P1 = 0
                elif self.game.card_last_chance_P1 != None:
                    self.game.card_last_chance_P1.change_position(pos.none)
                    self.game.card_last_chance_P1 = None
                    self.change_position(pos.highlighted)
                    self.game.card_last_chance_P1 = self
                    self.game.advanced_thinking_P1 = max(self.cost.get() - thinking, 0)
            else:
                if self.game.card_last_chance_P2 == None:
                    self.change_position(pos.highlighted)
                    self.game.card_last_chance_P2 = self
                    self.game.advanced_thinking_P2 = max(self.cost.get() - thinking, 0)
                elif self.game.card_last_chance_P2 == self:
                    self.game.card_last_chance_P2.change_position(pos.none)
                    self.game.card_last_chance_P2 = None
                    self.game.advanced_thinking_P2 = 0
                elif self.game.card_last_chance_P2 != None:
                    self.game.card_last_chance_P2.change_position(pos.none)
                    self.game.card_last_chance_P2 = None
                    self.change_position(pos.highlighted)
                    self.game.card_last_chance_P2 = self
                    self.game.advanced_thinking_P2 = max(self.cost.get() - thinking, 0)

    def play_effect(self, position):
        from_hand = (self.place == self.game.friendly_hand)
        if from_hand:
            self.change_position(pos.highlighted)
        target_field = self.game.friendly_field if self.game.friendly_hand.owner == self.owner else self.game.opposing_field
        target_bench = self.game.friendly_bench if self.game.friendly_hand.owner == self.owner else self.game.opposing_bench
        if len(target_field) < 5:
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
                self.game.info.change_thinking_to(self.owner, -self.cost.get(), diff=True)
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
            def glow_effect(step):
                if step < 20:
                    color_self = interpolate_color_round_trip(dict_ID_color[self.ID], "#FFA500", step, 20)
                    color_opponent = interpolate_color_round_trip(dict_ID_color[opponent.ID], "#FFA500", step, 20)
                    if self.graphic != None:
                        self.inner_card.configure(bg=color_self)
                        self.name_wdg.configure(bg=color_self)
                        self.cost_wdg.configure(bg=color_self)
                        self.type_wdg.configure(bg=color_self)
                        self.description_wdg.configure(bg=color_self)
                    if opponent.graphic != None:
                        opponent.inner_card.configure(bg=color_opponent)
                        opponent.name_wdg.configure(bg=color_opponent)
                        opponent.cost_wdg.configure(bg=color_opponent)
                        opponent.type_wdg.configure(bg=color_opponent)
                        opponent.description_wdg.configure(bg=color_opponent)
                    self.game.frame.after(50, glow_effect, step + 1)
                else:
                    if self.graphic != None:
                        self.inner_card.configure(bg=dict_ID_color[self.ID])
                        self.name_wdg.configure(bg=dict_ID_color[self.ID])
                        self.cost_wdg.configure(bg=dict_ID_color[self.ID])
                        self.type_wdg.configure(bg=dict_ID_color[self.ID])
                        self.description_wdg.configure(bg=dict_ID_color[self.ID])
                    if opponent.graphic != None:
                        opponent.inner_card.configure(bg=dict_ID_color[opponent.ID])
                        opponent.name_wdg.configure(bg=dict_ID_color[opponent.ID])
                        opponent.cost_wdg.configure(bg=dict_ID_color[opponent.ID])
                        opponent.type_wdg.configure(bg=dict_ID_color[opponent.ID])
                        opponent.description_wdg.configure(bg=dict_ID_color[opponent.ID])
                
            valid = opponent.position == pos.defense or len([card for card in self.game.opposing_field.cards if card.position == pos.defense]) == 0
            if valid or (key.flying in self.all_keywords()):
                glow_effect(0)
                self.tired = True
                to_remove = []
                own_position_stat = self.get_position_stat()
                opponent_position_stat = opponent.get_position_stat()
                self_damage = opponent_position_stat if not (key.distance in self.all_keywords()) else 0
                self.give_position_stat(-self_damage)
                opponent.give_position_stat(-own_position_stat)
                self.attack_button.state(["disabled"])
                self.defense_button.state(["disabled"])
                if opponent.should_die():
                    to_remove.append(opponent)
                    opponent.attack_button.state(["disabled"])
                    opponent.defense_button.state(["disabled"])
                else:
                    opponent.effect(step.defended, opponent, self.game)
                if self.should_die():
                    to_remove.append(self)
                else:
                    self.effect(step.attacked, self, self.game)
                self.game.info.general_info_button.configure(text="End turn")
                injure_step(self.game, to_remove)

    def attack_effect(self):
        if (self.place == self.game.friendly_hand and self.game.state == state.playing) and (self.attack.get() > 0):
            self.play_effect(pos.attack)
        elif (self.place == self.game.friendly_field and self.game.state == state.base and (not self.game.last_chance)):
            self.combat_effect()
            
    def defense_effect(self):
        if (self.place == self.game.friendly_hand and self.game.state == state.playing and self.defense.get() > 0):
            self.play_effect(pos.defense)
        elif (self.place == self.game.friendly_field) and (key.defender_attack in self.all_keywords()) and (self.game.state == state.base)  and (not self.game.last_chance):
            self.combat_effect()

    def tkinter_display(self, frame):
        self.tkinter_display_base(frame)
        play_frame = ttk.Frame(self.inner_card)
        play_frame.grid(column=0, row=3, columnspan=2, sticky=(N, S, E, W))
        play_frame.grid_rowconfigure(0, weight=1)
        play_frame.grid_columnconfigure(0, weight=1)
        play_frame.grid_columnconfigure(1, weight=1)
        self.attack_button = ttk.Button(play_frame, textvariable=self.attack, style="Attack.TButton", command=self.attack_effect)
        self.attack_button.grid(column=0, row=0, sticky=(N, S, E, W))
        if (self.tired or self.position == pos.defense):
            self.attack_button.state(["disabled"])
        self.defense_button = ttk.Button(play_frame, textvariable=self.defense, style="Defense.TButton", command=self.defense_effect)
        self.defense_button.grid(column=1, row=0, sticky=(N, S, E, W))
        if (self.tired or self.position == pos.attack):
            self.defense_button.state(["disabled"])

    def add_gear(self, gear):
        self.gear = gear
        self.descript += "\nGEAR: " + gear.descript
        self.give_stats(gear.attack.get(), gear.defense.get())
        self.description_wdg['state'] = 'normal'
        self.description_wdg.delete(1.0, END)
        self.description_wdg.insert(END, self.descript)
        apply_bold_to_all_words(self.description_wdg)
        self.description_wdg['state'] = 'disabled'
    
    def remove_gear(self, change_stats=True):
        if not self.gear == None:
            self.descript = self.init_descript
            if change_stats:
                self.give_stats(-self.gear.attack.get(), -self.gear.defense.get())
            # if self.place == self.game.friendly_field or self.place == self.game.opposing_field or self.place == self.game.friendly_hand:
            if self.graphic != None:
                self.description_wdg['state'] = 'normal'
                self.description_wdg.delete(1.0, END)
                self.description_wdg.insert(END, self.descript)
                apply_bold_to_all_words(self.description_wdg)
                self.description_wdg['state'] = 'disabled'
            self.gear.number = -999
            self.gear = None
            
class Tactic(Card):
    def __init__(self, Identity, Name, Rarity, Cost, Description, Effect, Keywords, Position=pos.none):
        super().__init__(Identity, Name, Rarity, Cost, Description, Keywords, Position)
        self.effect = Effect
        self.init_effect = Effect
        self.type = "TACTIC"

    def play_effect(self, position=pos.none):
        from_hand = (self.place == self.game.friendly_hand)
        self.place.remove_card(self.number)
        if from_hand and (not self.game.last_chance):
            self.game.info.change_thinking_to(self.owner, -self.cost.get(), diff=True)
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

    def action_effect(self):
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
        elif (self.place == self.game.friendly_hand) & (self.cost.get() <= thinking) & (self.game.state == state.base) & (not self.game.last_chance):
            self.play_effect()
        elif (self.game.state == state.targeting):
            self.game.target = self
            self.game.indicator_target.set(1)
        elif (self.place == self.game.friendly_hand) & (self.game.state == state.base) & (self.game.last_chance) & (self.cost.get() <= thinking + int(self.game.info.turn/2)) & (key.last_chance in self.keywords):
            if self.owner == "P1":
                if self.game.card_last_chance_P1 == None:
                    self.change_position(pos.highlighted)
                    self.game.card_last_chance_P1 = self
                    self.game.advanced_thinking_P1 = max(self.cost.get() - thinking, 0)
                elif self.game.card_last_chance_P1 == self:
                    self.game.card_last_chance_P1.change_position(pos.none)
                    self.game.card_last_chance_P1 = None
                    self.game.advanced_thinking_P1 = 0
                elif self.game.card_last_chance_P1 != None:
                    self.game.card_last_chance_P1.change_position(pos.none)
                    self.game.card_last_chance_P1 = None
                    self.change_position(pos.highlighted)
                    self.game.card_last_chance_P1 = self
                    self.game.advanced_thinking_P1 = max(self.cost.get() - thinking, 0)
            else:
                if self.game.card_last_chance_P2 == None:
                    self.change_position(pos.highlighted)
                    self.game.card_last_chance_P2 = self
                    self.game.advanced_thinking_P2 = max(self.cost.get() - thinking, 0)
                elif self.game.card_last_chance_P2 == self:
                    self.game.card_last_chance_P2.change_position(pos.none)
                    self.game.card_last_chance_P2 = None
                    self.game.advanced_thinking_P2 = 0
                elif self.game.card_last_chance_P2 != None:
                    self.game.card_last_chance_P2.change_position(pos.none)
                    self.game.card_last_chance_P2 = None
                    self.change_position(pos.highlighted)
                    self.game.card_last_chance_P2 = self
                    self.game.advanced_thinking_P2 = max(self.cost.get() - thinking, 0)

class Gear(Card):
    def __init__(self, Identity, Name, Rarity, Cost, ATK, DEF, Description, Keywords, Position=pos.none):
        super().__init__(Identity, Name, Rarity, Cost, Description, Keywords, Position)
        self.attack = IntVar(value=ATK)
        self.defense = IntVar(value=DEF)
        self.init_attack = ATK
        self.init_defense = DEF
        self.type = "GEAR"

    def tkinter_display(self, frame):
        self.tkinter_display_base(frame)
        play_frame = ttk.Frame(self.inner_card)
        play_frame.grid(column=0, row=3, columnspan=2, sticky=(N, S, E, W))
        play_frame.grid_rowconfigure(0, weight=1)
        play_frame.grid_columnconfigure(0, weight=1)
        play_frame.grid_columnconfigure(1, weight=1)
        self.attack_button = ttk.Button(play_frame, textvariable=self.attack, style="Attack.TButton")
        self.attack_button.grid(column=0, row=0, sticky=(N, S, E, W))
        self.attack_button.state(["disabled"])
        self.defense_button = ttk.Button(play_frame, textvariable=self.defense, style="Defense.TButton")
        self.defense_button.grid(column=1, row=0, sticky=(N, S, E, W))
        self.defense_button.state(["disabled"])

    def play_effect(self, position=pos.none):
        target_field = self.game.friendly_field if self.game.friendly_hand.owner == self.owner else self.game.opposing_field
        reduction = len([target_field.cards[i] for i in range(len(target_field.cards)) if key.reduce_gear_cost in target_field.cards[i].all_keywords()])
        real_cost = max(self.cost.get() - reduction, 0)
        if len([target_field.cards[i] for i in range(len(target_field.cards)) if target_field.cards[i].gear == None]) > 0:
            from_hand = (self.place == self.game.friendly_hand)
            if from_hand:
                self.change_position(pos.highlighted)
            gear_target = until_target_in(self.game, [target_field], self.owner, "Choose receiver {}".format(self.name), for_gear=True)
            if from_hand:
                self.change_position(pos.none)
            if gear_target != None:
                def glow_effect(step):
                    if self.place == self.game.friendly_hand:
                        if step < 20:
                            color_target = interpolate_color_round_trip(dict_ID_color[gear_target.ID], "#FFD700", step, 20)
                            if gear_target.graphic != None:
                                gear_target.inner_card.configure(bg=color_target)
                                gear_target.name_wdg.configure(bg=color_target)
                                gear_target.cost_wdg.configure(bg=color_target)
                                gear_target.type_wdg.configure(bg=color_target)
                                gear_target.description_wdg.configure(bg=color_target)
                            self.game.frame.after(50, glow_effect, step + 1)
                        else:
                            if gear_target.graphic != None:
                                gear_target.inner_card.configure(bg=dict_ID_color[gear_target.ID])
                                gear_target.name_wdg.configure(bg=dict_ID_color[gear_target.ID])
                                gear_target.cost_wdg.configure(bg=dict_ID_color[gear_target.ID])
                                gear_target.type_wdg.configure(bg=dict_ID_color[gear_target.ID])
                                gear_target.description_wdg.configure(bg=dict_ID_color[gear_target.ID])

                glow_effect(0)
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

    def action_effect(self):
        if not self.game.deck_selection:
            thinking = self.game.info.P1_thinking[0] if self.game.friendly_hand.owner == "P1" else self.game.info.P2_thinking[0]
            target_field = self.game.friendly_field if self.game.friendly_hand.owner == self.owner else self.game.opposing_field
            reduction = len([target_field.cards[i] for i in range(len(target_field.cards)) if key.reduce_gear_cost in target_field.cards[i].all_keywords()])
            real_cost = max(self.cost.get() - reduction, 0)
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
