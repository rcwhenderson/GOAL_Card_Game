from tkinter import *
from tkinter import ttk
import numpy as np
import json
from tools import *
from display_places import GraphicPlace, FieldPlace, ButtonPlace, GraphicDeck, GenInfo, OpponentInfo
from display_card_classes import DisplayCard, DisplayPlayerGear
    
class Gameboard:
    def __init__(self, root, content, screen_width, screen_height, connection, player, deck_app=None):
        self.connection = connection
        self.player = player
        self.opposing_player = "Player 1" if player == "Player 2" else "Player 2"
        self.root = root
        self.content = content
        self.card_width = 150/1536*screen_width
        self.card_height = 220/864*screen_height
        self.hand_width = 1150/1536*screen_width
        self.hand_height = 240/864*screen_height
        self.deck_app = deck_app
        self.interactive = False
        # The server asked us to pick a target: (tag, allowed places, have_to_select)
        self.targeting = False
        self.target_request = None
        # The server asked for the position of a player being played: (place, number)
        self.choosing_position = False
        self.position_request = None
        # Start of game: hand cards clicked to be sent back to the deck
        self.mulliganing = False
        self.mulligan_selection = []
        self.opposing_preview = None  # cards of the opposing deck shown during the mulligan
        if deck_app == None:
            # Deck builder mode (deck_app given) has no server to talk to.
            self.ask_for_deck_name()
            print(f"Deck name: {self.deck_name}")
            self.send({"action": "deck_name", "deck_name": self.deck_name})
            self.create_board()

    def ask_for_deck_name(self):
        with open('decks.json', 'r') as file:
            deck_names = [deck["name"] for deck in json.load(file)]

        def submit(event=None):
            selection = listbox.curselection()
            if not selection:
                error_label.config(text="Please pick a deck.")
                return
            self.deck_name = deck_names[selection[0]]
            deck_window.destroy()

        deck_window = Toplevel(self.root)
        deck_window.title("Choose your deck")

        label = Label(deck_window, text="Choose your deck:")
        label.pack(pady=10, padx=20)

        list_frame = Frame(deck_window)
        list_frame.pack(padx=20, pady=5, fill=BOTH, expand=True)
        listbox = Listbox(list_frame, height=min(max(len(deck_names), 3), 15), width=max([len(name) for name in deck_names], default=20) + 4, exportselection=False)
        scrollbar = Scrollbar(list_frame, orient=VERTICAL, command=listbox.yview)
        listbox.configure(yscrollcommand=scrollbar.set)
        listbox.pack(side=LEFT, fill=BOTH, expand=True)
        scrollbar.pack(side=RIGHT, fill=Y)
        for name in deck_names:
            listbox.insert(END, name)
        if deck_names:
            listbox.selection_set(0)
            listbox.focus_set()
        listbox.bind("<Double-Button-1>", submit)
        listbox.bind("<Return>", submit)

        submit_button = Button(deck_window, text="Play", command=submit)
        submit_button.pack(pady=10)

        error_label = Label(deck_window, text="" if deck_names else "No decks found in decks.json", fg="red")
        error_label.pack(pady=5)
        
        deck_window.transient(self.root)
        deck_window.grab_set()
        self.root.wait_window(deck_window)

    def submit_target(self, place_name, number):
        """Called when something is clicked while targeting; ignored if not a valid target."""
        tag, places, have_to_select = self.target_request
        if place_name in places or (place_name == "Infos" and not have_to_select):
            self.targeting = False
            self.target_request = None
            self.infos.update_instructions("")
            self.send({"action": "target", "tag": tag, "place": place_name, "number": number})

    def submit_position(self, position):
        """Called when a position is chosen for the player being played (pos.none cancels)."""
        place, number = self.position_request
        print("Position chosen:", position)
        self.choosing_position = False
        self.position_request = None
        self.send({"action": "position_chosen", "place": place, "number": number, "position": position})

    def toggle_mulligan(self, card):
        if card in self.mulligan_selection:
            self.mulligan_selection.remove(card)
            card.change_position(pos.none)
        else:
            self.mulligan_selection.append(card)
            card.change_position(pos.highlighted)

    def end_mulligan(self):
        numbers = [card.number for card in self.mulligan_selection]
        for card in self.mulligan_selection:
            card.change_position(pos.none)
        self.mulligan_selection = []
        self.mulliganing = False
        if self.opposing_preview != None:
            self.opposing_preview.graphic.destroy()
            self.opposing_preview = None
        self.infos.general_info_button.configure(text="End turn", state="disabled", background="lightgray")
        self.infos.update_instructions("Waiting for your opponent's mulligan...")
        self.send({"action": "mulligan", "numbers": numbers})

    def show_opposing_preview(self, cards):
        """Cover the (still empty) opposing field with some cards of the opposing deck."""
        self.opposing_preview = GraphicPlace(self, self.content, "mistyrose", 0, 0, self.hand_width, self.hand_height, "Opposing Deck Preview")
        for data in cards:
            card = self.display_card_from_data(data)
            card.add_gameboard(self)
            card.move_to(self.opposing_preview)

    def create_board(self):
        self.opposing_field = FieldPlace(self, self.content, "mistyrose", 0, 0, self.hand_height, "Opposing Field")
        self.friendly_field = FieldPlace(self, self.content, "honeydew", 1, 0, self.hand_height, "Friendly Field")
        self.hand = GraphicPlace(self, self.content, "azure", 2, 0, self.hand_width, self.hand_height, "Friendly Hand")
        self.opposing_box = OpponentInfo(self, self.content, "mistyrose", 0, 1, self.card_width, self.hand_height, "Opposing Team Infos")
        self.infos = GenInfo(self, self.content, "khaki", 0, 2, self.card_width, self.hand_height, "Infos")
        self.bench = ButtonPlace(self, self.content, "honeydew", 1, 1, self.card_width, self.hand_height, "Friendly Bench")
        self.hospital = ButtonPlace(self, self.content, "honeydew", 1, 2, self.card_width, self.hand_height, "Friendly Hospital")
        self.deck = GraphicDeck(self, self.content, "darkslateblue", 2, 1, self.card_width, self.hand_height, "Friendly Deck", "white")
        self.exile = ButtonPlace(self, self.content, "skyblue", 2, 2, self.card_width, self.hand_height, "Friendly Exile")
        self.dict_places = {"Opposing Field": self.opposing_field, "Friendly Field": self.friendly_field, "Friendly Hand": self.hand, "Opposing Team Infos": self.opposing_box, "Infos": self.infos, "Friendly Bench": self.bench, "Friendly Hospital": self.hospital, "Friendly Deck": self.deck, "Friendly Exile": self.exile}
        
    def act_on(self, instruction):
        if instruction["action"] == "mulligan":
            self.mulliganing = True
            self.mulligan_selection = []
            self.show_opposing_preview(instruction["opposing_cards"])
            self.infos.update_instructions("Mulligan: click the cards you want to shuffle back into your deck, then click End mulligan.\nTop row: some cards of your opponent's deck")
            self.infos.general_info_button.configure(text="End mulligan", state="normal", background="khaki")
        if instruction["action"] == "message":
            self.infos.update_instructions(instruction["text"])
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
            card = self.display_card_from_data(instruction["card"])
            card.add_gameboard(self)
            card.move_to(self.dict_places[instruction["place"]])
        if instruction["action"] == "remove":
            card = self.dict_places[instruction["place"]][instruction["number"]]
            card.remove_from_place()
            if card.graphic != None:
                card.graphic.destroy()  # the server sends "create" if the card shows up again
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
            player_abrev = {"Player 1": "P1", "Player 2": "P2", "Both": "P1+P2"}[instruction["active_player"]]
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
            self.target_request = (instruction["tag"], instruction["place"], instruction["have_to_select"])
            self.targeting = True
            self.infos.update_instructions(instruction.get("message", "Choose a target"))
        if instruction["action"] == "ask_for_position":
            self.position_request = (instruction["place"], instruction["number"])
            self.choosing_position = True
        if instruction["action"] == "deck_size":
            if "Opposing Deck" in self.dict_places:
                self.dict_places["Opposing Deck"].display_size.set(instruction["size"])
        if instruction["action"] == "change_position":
            card = self.dict_places[instruction["place"]][instruction["number"]]
            card.change_position(instruction["new_position"])
        if instruction["action"] == "new_description":
            card = self.dict_places[instruction["place"]][instruction["number"]]
            card.change_description(instruction["description"])
        if instruction["action"] == "game_over":
            self.game_over_screen(instruction)
        if instruction["action"] == "position_decision":
            card = self.dict_places[instruction["place"]][instruction["number"]]
            card.position_window()
            
    def display_card_from_data(self, data):
        """Build the client card from the server's description of it, current stats included."""
        if "attack" in data:
            return DisplayPlayerGear(data["ID"], data["name"], data["rare"], data["cost"], data["attack"], data["defense"], data["descript"], data["type"], data["position"])
        return DisplayCard(data["ID"], data["name"], data["rare"], data["cost"], data["descript"], data["type"], data["position"])

    def game_over_screen(self, result):
        self.interactive = False
        if result["winner"] is None:
            title = "It's a tie!"
        elif result["winner"] == self.player:
            title = "You win!"
        else:
            title = "You lose..."
        own = result["P1_score"] if self.player == "Player 1" else result["P2_score"]
        opp = result["P2_score"] if self.player == "Player 1" else result["P1_score"]
        popup = Toplevel(self.root, background="khaki")
        popup.title("Game Over")
        popup.transient(self.root)
        Label(popup, text=title, background="khaki", font=("Arial", 28, "bold")).grid(row=0, column=0, padx=40, pady=(30, 10))
        Label(popup, text=f"Final score: {own} - {opp}", background="khaki", font=("Arial", 16)).grid(row=1, column=0, padx=40, pady=5)
        Label(popup, text=f"After round {result['round']}", background="khaki", font=("Arial", 12)).grid(row=2, column=0, padx=40, pady=5)
        Button(popup, text="Quit", command=self.root.quit, font=("Arial", 12)).grid(row=3, column=0, pady=(10, 30))

    def send(self, instruction):
        self.connection.send(instruction)
