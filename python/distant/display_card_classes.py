import numpy as np
from tkinter import *
from tkinter import ttk
from tools import *
from emblems import Emblem
from animations import Animation, Glow, GLOW_COLOR, float_text, mix_colors, round_trip

RING_WIDTH = 4  # outer ring of a card: gold if it can be targeted, blue if it can be played, pink if it asks for a choice
RING_COLOR = {"target": "gold", "playable": "deepskyblue", "source": "deeppink"}

class DisplayCard():
    def __init__(self, Identity, Name, Rarity, Cost, Description, Type, Position=pos.none):
        self.ID = Identity
        self.name = Name
        self.rare = Rarity
        self.cost = IntVar()
        self.cost.set(Cost)
        self.descript = Description
        self.position = Position
        self.graphic = None
        self.number = -999
        self.place = None
        self.type = Type
        self.playable = False
        self.ring = None  # "target", "playable", "source" or None
        self.flash_strength = 0  # 0: normal border, 1: fully in the combat color
        self.flash_animation = None
        self.n_floating = 0
        
    def __str__(self):
        return f"({self.cost.get()}) {self.name}"

    def add_gameboard(self, Gameboard):
        self.Gameboard = Gameboard

    def tkinter_display_base(self, frame):
        self.display_cost = IntVar()
        self.display_cost.set(self.cost)
        self.graphic = Frame(frame, width=self.Gameboard.card_width, height=self.Gameboard.card_height, highlightthickness=RING_WIDTH)
        self.paint_border()
        background_inner = dict_ID_color[self.ID]
        self.graphic.grid_propagate(False)
        self.graphic.grid_rowconfigure(0, weight=1)
        self.graphic.grid_columnconfigure(0, weight=1)
        self.inner_card = Frame(self.graphic, background=background_inner)
        self.inner_card.grid_rowconfigure(3, weight=1)  # the description
        self.inner_card.grid_columnconfigure(0, weight=1)  # the name; the cost only takes what it needs
        self.inner_card.grid(column=0, row=0, padx=2, pady=2, sticky=(N, S, E, W))
        self.inner_card.bind("<Button-1>", lambda e: self.action_effect())
        self.name_wdg = Label(self.inner_card, text=self.name, width=1, pady=5, background=dict_ID_dark[self.ID], font=scaled_font(9, "bold"), anchor="w", foreground=dict_rare_color[self.rare])
        self.name_wdg.grid(column=0, row=0, sticky=(E, W))
        self.name_wdg.bind("<Button-1>", lambda e: self.action_effect())
        self.cost_wdg = Label(self.inner_card, textvariable=self.cost, background="#14324F", font=scaled_font(12, "bold"), foreground="white", padx=6)
        self.cost_wdg.grid(column=1, row=0, sticky=(N, S, E, W))
        self.cost_wdg.bind("<Button-1>", lambda e: self.action_effect())
        self.type_wdg = Label(self.inner_card, text=self.type.capitalize(), background=dict_ID_color[self.ID], font=scaled_font(8, "bold"), anchor="center", foreground=dict_type_color[self.type])
        self.type_wdg.grid(column=0, row=1, columnspan=2)
        self.type_wdg.bind("<Button-1>", lambda e: self.action_effect())
        self.description_wdg = Text(self.inner_card, background=dict_ID_color[self.ID], height=1, width=1, wrap="word", borderwidth=0, highlightthickness=0, padx=5, cursor="arrow", font=scaled_font(10))
        self.description_wdg.insert(1.0, self.descript)
        apply_bold_to_all_words(self.description_wdg)
        self.description_wdg['state'] = 'disabled'
        self.description_wdg.grid(column=0, row=3, columnspan=2, sticky=(N, S, E, W))
        self.emblem = Emblem(self.inner_card, self.ID, dict_ID_dark[self.ID], background_inner)
        self.emblem.grid(column=0, row=2, columnspan=2, sticky=(E, W), pady=3)
        self.emblem.bind("<Button-1>", lambda e: self.action_effect())
        self.resize_emblem()
        self.description_wdg.bind("<Button-1>", lambda e: self.action_effect())
        self.glow = Glow([self.inner_card, self.type_wdg, self.description_wdg, self.emblem], background_inner)
        return self.graphic

    def resize_emblem(self):
        height = self.Gameboard.emblem_height
        if height > 0:
            self.emblem.configure(height=height)
            self.emblem.grid()
        else:
            self.emblem.grid_remove()

    def resize(self):
        """Take the card size of the board again. The texts follow through the scaled fonts."""
        self.graphic.configure(width=self.Gameboard.card_width, height=self.Gameboard.card_height)
        self.resize_emblem()

    def paint_border(self):
        """Border: position color inside, ring (target/playable) outside, both covered by a combat flash."""
        border = dict_pos_color[self.position]
        ring = RING_COLOR.get(self.ring, border)
        if self.flash_strength > 0:
            border = mix_colors(self.graphic, border, dict_pos_color["COMBAT"], self.flash_strength)
            ring = mix_colors(self.graphic, ring, dict_pos_color["COMBAT"], self.flash_strength)
        self.graphic.config(bg=border, highlightbackground=ring, highlightcolor=ring)

    def set_ring(self, ring):
        if ring != self.ring:
            self.ring = ring
            self.paint_border()

    def flash_border(self):
        def apply(progress):
            self.flash_strength = round_trip(progress * 2 % 1)  # two flashes
            self.paint_border()
        if self.flash_animation != None:
            self.flash_animation.cancel()
        self.flash_animation = Animation(self.graphic, 1200, apply)

    def float_stats(self, attack, defense, color):
        def end():
            self.n_floating -= 1
        float_text(self.graphic, f"{attack:+d} / {defense:+d}", color, slot=self.n_floating % 3, on_click=self.action_effect, on_end=end)
        self.n_floating += 1
    
    def tkinter_display(self, frame):
        self.tkinter_display_base(frame)
    
    def change_description(self, new_description):
        self.descript = new_description
        self.description_wdg['state'] = 'normal'
        self.description_wdg.delete(1.0, END)
        self.description_wdg.insert(1.0, self.descript)
        apply_bold_to_all_words(self.description_wdg)
        self.description_wdg['state'] = 'disabled'
        
    def change_cost(self, new_cost):
        self.cost.set(new_cost)
        
    def add_to(self, place):
        self.place = place
        place.list_gridded.append(self)
        print(f"Added {self.name} to {place.name}")
        self.number = len(place.list_gridded) - 1
        print(f"Number: {self.number}")
        if self.graphic ==  None:
            self.tkinter_display(place.graphic)
            self.graphic.grid(column=self.number, row=0,  padx=5, pady=5)
        else:
            self.graphic.grid(column=self.number, row=0,  padx=5, pady=5, in_=place.graphic)
        
    def remove_from_place(self):
        if self.place != None:
            self.place.list_gridded.remove(self)
            for i, card in enumerate(self.place):
                card.number = i
                card.graphic.grid(column=i, row=0,  padx=5, pady=5)
        if self.graphic != None:
            self.graphic.grid_forget()
        self.place = None
        self.number = -999
        
    def move_to(self, place):
        self.remove_from_place()
        self.add_to(place)
        
    def action_effect(self):
        if self.Gameboard.paused:
            return
        if self.Gameboard.deck_app == None:  # deck builder cards have no place
            print(f"Action effect for {self.name} at number {self.number} and place {self.place.name}")
        if self.Gameboard.deck_app != None:
            n_cards_already = len([card for card in self.Gameboard.deck_app.selected_cards if card.ID == self.ID])
            n_same_cards_already = len([card for card in self.Gameboard.deck_app.selected_cards if card.name == self.name])
            limit_cards = 3 if self.rare == rare.substitute else (2 if self.rare == rare.starter else 1)
            limit_ID = 15 if self.importance == "main" else (9 if self.importance == "secondary" else 6)
            if (n_cards_already < limit_ID) and (n_same_cards_already < limit_cards):
                self.Gameboard.deck_app.selected_cards.append(self)
            self.Gameboard.deck_app.update_selected_treeview()
        elif self.Gameboard.mulliganing:
            if self.place.name == "Friendly Hand":
                self.Gameboard.toggle_mulligan(self)
        elif self.Gameboard.interactive and not self.Gameboard.is_choosing():
            data = {"action": "main_action", "place": self.place.name, "number": self.number}
            self.Gameboard.send(data)
        elif self.Gameboard.targeting:
            self.Gameboard.submit_target(self.place.name, self.number)
            
    def change_position(self, new_position):
        self.position = new_position
        self.paint_border()

class DisplayPlayerGear(DisplayCard):
    def __init__(self, Identity, Name, Rarity, Cost, ATK, DEF, Description, Type, Position=pos.none, base_attack=None, base_defense=None):
        super().__init__(Identity, Name, Rarity, Cost, Description, Type, Position)
        # Printed stats, to show in color those that have changed
        self.base_attack = ATK if base_attack is None else base_attack
        self.base_defense = DEF if base_defense is None else base_defense
        self.attack = IntVar()
        self.attack.set(ATK)
        self.defense = IntVar()
        self.defense.set(DEF)
        self.deactivated = True
        
    def __str__(self):
        return f"({self.cost.get()}) {self.name}: {self.attack.get()}/{self.defense.get()}"

    def tkinter_display(self, frame):
        self.tkinter_display_base(frame)
        play_frame = ttk.Frame(self.inner_card)
        play_frame.grid(column=0, row=4, columnspan=2, sticky=(N, S, E, W))
        play_frame.grid_rowconfigure(0, weight=1)
        play_frame.grid_columnconfigure(0, weight=1)
        play_frame.grid_columnconfigure(1, weight=1)
        self.attack_button = ttk.Button(play_frame, textvariable=self.attack, style="Attack.TButton", command=self.attack_effect)
        self.attack_button.grid(column=0, row=0, sticky=(N, S, E, W))
        if (self.deactivated or self.position == pos.defense):
            self.attack_button.state(["disabled"])
        self.defense_button = ttk.Button(play_frame, textvariable=self.defense, style="Defense.TButton", command=self.defense_effect)
        self.defense_button.grid(column=1, row=0, sticky=(N, S, E, W))
        if (self.deactivated or self.position == pos.attack):
            self.defense_button.state(["disabled"])
        self.color_stats()

    def color_stats(self):
        for button, style, value, base in ((self.attack_button, "Attack.TButton", self.attack.get(), self.base_attack),
                                           (self.defense_button, "Defense.TButton", self.defense.get(), self.base_defense)):
            change = "Up." if value > base else ("Down." if value < base else "Same.")
            button.configure(style=change + style)
            
    def position_window(self):
        self.Gameboard.popup = Toplevel(self.Gameboard.root)
        self.Gameboard.popup.title("Change Position")
        self.Gameboard.open_window(self.Gameboard.popup)
        message_label = ttk.Label(self.Gameboard.popup, text="Do you want to change the position?", background=PITCH, foreground="white", font=("Arial", 14))
        message_label.grid(row=0, column=0, columnspan=2, padx=10, pady=10)
        style_button = "BigAttack.TButton" if self.position == pos.defense else "BigDefense.TButton"
        end_button = ttk.Button(self.Gameboard.popup, text="Change Position", command=self.change_button_effect, style=style_button)
        end_button.grid(row=1, column=0, padx=10, pady=10, sticky=(N, S, E, W))
        cancel_button = ttk.Button(self.Gameboard.popup, text="Cancel", command=self.close_button_effect, style="End.TButton")
        cancel_button.grid(row=1, column=1, padx=10, pady=10, sticky=(N, S, E, W))
        for i in range(2):
            self.Gameboard.popup.grid_columnconfigure(i, weight=1)
        self.Gameboard.popup.grid_rowconfigure(1, weight=1)

    def change_button_effect(self):
        if self.Gameboard.paused:
            return
        self.Gameboard.send({"action": "position_decision", "place": self.place.name, "number": self.number})
        self.Gameboard.popup.destroy()
        
    def close_button_effect(self):
        self.Gameboard.popup.destroy()

    def deactivate(self):
        self.deactivated = True
        self.attack_button.state(["disabled"])
        self.defense_button.state(["disabled"])
        
    def activate(self):
        self.deactivated = False
        if self.position == pos.attack:
            self.attack_button.state(["!disabled"])
            self.defense_button.state(["disabled"])
        elif self.position == pos.defense:
            self.attack_button.state(["disabled"])
            self.defense_button.state(["!disabled"])
        else:
            self.attack_button.state(["!disabled"])
            self.defense_button.state(["!disabled"])

    def change_position(self, new_position):
        self.position = new_position
        self.paint_border()
        if self.deactivated == False:
            if self.position == pos.attack:
                self.attack_button.state(["!disabled"])
                self.defense_button.state(["disabled"])
            elif self.position == pos.defense:
                self.attack_button.state(["disabled"])
                self.defense_button.state(["!disabled"])

    def change_stats(self, new_attack, new_defense):
        self.attack.set(new_attack)
        self.defense.set(new_defense)
        self.color_stats()
        
    def give_stats(self, attack, defense):
        self.change_stats(self.attack.get() + attack, self.defense.get() + defense)
        total = attack + defense
        color = GLOW_COLOR["gain" if total > 0 else ("loss" if total < 0 else "mixed")]
        self.glow.start(color)
        self.float_stats(attack, defense, color)
        
    def attack_effect(self):
        if self.Gameboard.paused:
            return
        if self.Gameboard.choosing_position and self.place.name == "Friendly Hand":
            self.Gameboard.submit_position(pos.attack)
        elif self.Gameboard.interactive and not self.Gameboard.is_choosing():
            data = {"action": "attack", "place": self.place.name, "number": self.number}
            self.Gameboard.send(data)
        
    def defense_effect(self):
        if self.Gameboard.paused:
            return
        if self.Gameboard.choosing_position and self.place.name == "Friendly Hand":
            self.Gameboard.submit_position(pos.defense)
        elif self.Gameboard.interactive and not self.Gameboard.is_choosing():
            data = {"action": "defense", "place": self.place.name, "number": self.number}
            self.Gameboard.send(data)