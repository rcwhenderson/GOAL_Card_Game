from tkinter import *
from tkinter import ttk
import numpy as np
from tkinter import messagebox
from decks import LONGEST_TEXTS, deck_problem, load_decks
from tools import *
from display_places import GraphicPlace, FieldPlace, LastTactic, PilePlace, GraphicDeck, GenInfo, OpponentInfo, Banner
from display_card_classes import DisplayCard, DisplayPlayerGear, RING_WIDTH
from animations import GLOW_COLOR

PLACE_PAD = 5  # empty space around each place of the board
HAND_SIZE = 7  # cards that must fit in the hand
MIN_BOARD_SIZE = (1000, 700)  # smaller, the texts would not fit any more
INJURY_MS = 700  # how long injured cards stay visible, in red, before they leave
    
class Gameboard:
    def __init__(self, root, content, screen_width, screen_height, connection, player, deck_app=None):
        self.connection = connection
        self.player = player
        self.opposing_player = "Player 1" if player == "Player 2" else "Player 2"
        self.root = root
        self.content = content
        # Card size at which the fonts have their normal size
        self.normal_card_width = 150/1536*screen_width
        self.normal_card_height = 220/864*screen_height
        self.card_width = round(self.normal_card_width)
        self.card_height = round(self.normal_card_height)
        self.emblem_height = round(self.card_height * 0.25)
        self.normal_board_size = (round(1450/1536*screen_width) + 6 * PLACE_PAD, round(720/864*screen_height) + 6 * PLACE_PAD)
        self.deck_app = deck_app
        self.interactive = False
        self.active_player = None
        self.round = 0  # 0: before the first round
        self.turn = None  # "1st", "2nd" or "LC" (Last chance, after both turns)
        self.first_player = None  # the one who plays the 1st turn of this round
        self.source_card = None  # card the current message is about, if it is on the board
        self.game_over = False
        self.leaving = False  # the player closed the deck choice
        self.deck_name = ""  # deck picked by the player
        self.rematch = False  # the player wants another game after this one
        # Set by act_on when the next messages must wait for an animation. Meanwhile the board
        # is behind the server's, so clicks are ignored (they could refer to the wrong card).
        self.pause_ms = 0
        self.paused = False
        # The server asked us to pick a target: (tag, allowed places, have_to_select, button text)
        self.targeting = False
        self.target_request = None
        self.target_cards = []  # cards that can be chosen
        # The server asked for the position of a player being played: (place, number)
        self.choosing_position = False
        self.position_request = None
        # The server asked us to pick a card in the window opened by PileList.choose_card
        self.picking_card = False
        # Secondary windows open now, the last one being the only one that can be clicked
        self.windows = []
        # Start of game: hand cards clicked to be sent back to the deck
        self.mulliganing = False
        self.mulligan_selection = []
        self.opposing_preview = None  # cards of the opposing deck shown during the mulligan
        if deck_app == None:
            # Deck builder mode (deck_app given) has no server to talk to.
            self.choose_deck()
            if not self.leaving:
                self.create_board()

    def choose_deck(self):
        """Ask for a deck and send it whole: the host may not have it."""
        deck = self.ask_for_deck()
        if deck is None:
            self.leaving = True
        else:
            self.deck_name = deck["name"]
            self.send({"action": "deck", "name": deck["name"], "cards": deck["cards"]})

    def ask_for_deck(self, button_text="Play", find_problem=deck_problem):
        """The deck picked by the player, or None if they closed the window.
        find_problem(name, cards) says why a deck can't be picked, or returns None."""
        decks = load_decks()
        deck_names = [deck["name"] for deck in decks]
        chosen = None

        def submit(event=None):
            nonlocal chosen
            selection = listbox.curselection()
            if not selection:
                error_label.config(text="Please pick a deck.")
                return
            deck = decks[selection[0]]
            problem = find_problem(deck["name"], deck["cards"])
            if problem is not None:
                error_label.config(text=problem)
                return
            chosen = deck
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

        submit_button = Button(deck_window, text=button_text, command=submit)
        submit_button.pack(pady=10)

        error_label = Label(deck_window, text="" if deck_names else "No decks yet: make one in the deck builder", fg=ERROR, wraplength=300)
        error_label.pack(pady=5)
        
        deck_window.transient(self.root)
        deck_window.grab_set()
        self.root.wait_window(deck_window)
        return chosen

    def open_window(self, window):
        """Block clicks on everything but this window until it is closed. It then goes back to the
        window opened before it, if any."""
        def on_destroy(event):
            if event.widget is window:  # also called for everything inside
                self.windows.remove(window)
                self.grab_last_window()

        self.windows.append(window)
        window.transient(self.root)  # stays above the main window, which would look frozen otherwise
        # A window can only block the others once it is on screen. Don't wait for that here:
        # the next messages of the server would be handled before the end of the current one.
        window.bind("<Map>", lambda event: self.grab_last_window() if event.widget is window else None)
        window.bind("<Destroy>", on_destroy)

    def grab_last_window(self):
        if self.windows:
            try:
                self.windows[-1].grab_set()
                self.windows[-1].focus_set()
            except TclError:
                pass  # not on screen yet, or the whole game is closing

    def is_choosing(self):
        """The server waits for a choice: nothing else can be done before answering."""
        return self.targeting or self.choosing_position or self.picking_card

    def submit_target(self, place_name, number):
        """Called when something is clicked while targeting; ignored if not a valid target."""
        tag, places, have_to_select, _ = self.target_request
        if place_name == "Infos":
            allowed = not have_to_select
        else:
            allowed = place_name in places and self.dict_places[place_name][number] in self.target_cards
        if allowed:
            self.targeting = False
            self.target_request = None
            self.target_cards = []
            self.show_message("")
            self.refresh_rings()
            self.infos.refresh_button()
            self.send({"action": "target", "tag": tag, "place": place_name, "number": number})

    def submit_position(self, position):
        """Called when a position is chosen for the player being played (pos.none cancels)."""
        place, number = self.position_request
        print("Position chosen:", position)
        self.choosing_position = False
        self.position_request = None
        self.show_message("")
        self.refresh_rings()
        self.infos.refresh_button()
        self.send({"action": "position_chosen", "place": place, "number": number, "position": position})

    def show_message(self, text, source=None, context=""):
        """Text of the banner. source: the card it is about, as described by the server."""
        self.banner.show(text, source, context)
        self.source_card = None
        if source is not None and "place" in source:
            self.source_card = self.dict_places[source["place"]][source["number"]]
        elif source is not None:
            # A tactic has left the hand when it asks for something, but it is shown as the last one
            side = "Friendly" if source["owner"] == self.player else "Opposing"
            self.source_card = next((card for card in self.last_tactics[side] if card.name == source["name"]), None)

    def refresh_rings(self):
        """Show the card asking for something, and which cards can be clicked: targets if we have
        to choose one, else playable cards."""
        can_play = self.interactive and not self.is_choosing()
        for place in (self.opposing_field, self.friendly_field, self.hand, *self.last_tactics.values()):
            for card in place:
                if self.targeting and card in self.target_cards:
                    card.set_ring("target")
                elif card is self.source_card:
                    card.set_ring("source")
                else:
                    card.set_ring("playable" if can_play and card.playable else None)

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
        self.infos.refresh_button()
        self.show_message("Waiting for your opponent's mulligan...")
        self.send({"action": "mulligan", "numbers": numbers})

    def show_opposing_preview(self, cards):
        """Cover the (still empty) opposing field with some cards of the opposing deck."""
        self.opposing_preview = GraphicPlace(self, self.content, OPPOSING, 0, 0, self.hand_width, self.place_height, "Opposing Deck Preview")
        for data in cards:
            card = self.display_card_from_data(data)
            card.add_gameboard(self)
            card.move_to(self.opposing_preview)

    def scale_fonts(self):
        """Fonts follow the width of the cards (names are on one line), or their area if they are
        shorter than normal (descriptions wrap, so they can use the width)."""
        width = self.card_width / self.normal_card_width
        height = self.card_height / self.normal_card_height
        scale_fonts(self.root, min(width, (width * height) ** 0.5))
        self.emblem_height = self.compute_emblem_height()

    def compute_emblem_height(self):
        """The same for all cards. 0, for no emblem, if the longest texts would not fit below it."""
        font = scaled_font(10)
        room = self.card_width - 2 * RING_WIDTH - 16
        n_lines = 0
        for text in LONGEST_TEXTS:
            lines, line = 1, ""
            for word in text.split():
                if line and font.measure(f"{line} {word}") > room:
                    lines, line = lines + 1, word
                else:
                    line = f"{line} {word}".strip()
            n_lines = max(n_lines, lines)
        height = round(self.card_height * 0.25)
        others = 2 * RING_WIDTH + 38 + sum(scaled_font(size, "bold").metrics("linespace") for size in (9, 8, 17))  # name, type, stats
        return height if height + others + n_lines * font.metrics("linespace") <= self.card_height else 0

    def compute_sizes(self, width, height):
        """Sizes of everything, to fill a board of this size."""
        width -= 6 * PLACE_PAD  # 3 columns and 3 rows
        height -= 6 * PLACE_PAD
        self.side_width = int(width * 150 / 1450)  # the two columns on the right
        self.hand_width = width - 2 * self.side_width
        self.place_height = height // 3
        # Cards have 5 pixels of space on each side, and places a border of 5
        self.card_width = max(min(self.side_width, (self.hand_width - 20) // HAND_SIZE - 10), 1)
        self.card_height = max(self.place_height - 20, 1)

    def resize_board(self, width, height):
        self.compute_sizes(width, height)
        self.scale_fonts()
        for place in (self.opposing_field, self.friendly_field, *self.last_tactics.values()):
            place.resize()
        for place in (self.hand, self.opposing_preview):
            if place != None:
                place.resize(self.hand_width, self.place_height)
        for place in (self.opposing_box, self.infos, self.bench, self.hospital, self.deck, self.exile):
            place.resize(self.side_width, self.place_height)

    def create_board(self):
        self.compute_sizes(*self.normal_board_size)
        self.banner = Banner(self, self.root)
        self.content.grid(row=1)  # below the banner
        self.root.rowconfigure(0, weight=0)
        self.root.rowconfigure(1, weight=1)
        self.banner.graphic.grid(row=0, column=0, sticky=(E, W))
        self.root.update_idletasks()
        width, height = self.normal_board_size
        # The board gets a bit smaller if the screen has no room left for the banner
        height = max(min(height + self.banner.graphic.winfo_reqheight(), round(0.9 * self.root.winfo_screenheight())), height)
        self.root.geometry(f"{width}x{height}")
        self.root.minsize(*MIN_BOARD_SIZE)
        self.opposing_field = FieldPlace(self, self.content, OPPOSING, 0, 0, "Opposing Field")
        self.friendly_field = FieldPlace(self, self.content, OWN, 1, 0, "Friendly Field")
        self.last_tactics = {"Opposing": LastTactic(self, self.content, OPPOSING, 0, 0, "Opposing Last Tactic"),
                             "Friendly": LastTactic(self, self.content, OWN, 1, 0, "Friendly Last Tactic")}
        self.hand = GraphicPlace(self, self.content, HAND, 2, 0, self.hand_width, self.place_height, "Friendly Hand")
        self.opposing_box = OpponentInfo(self, self.content, OPPOSING, 0, 1, self.side_width, self.place_height, "Opposing Team Infos")
        self.infos = GenInfo(self, self.content, INFOS, 0, 2, self.side_width, self.place_height, "Infos")
        self.bench = PilePlace(self, self.content, OWN, 1, 1, self.side_width, self.place_height, "Friendly Bench")
        self.hospital = PilePlace(self, self.content, OWN, 1, 2, self.side_width, self.place_height, "Friendly Hospital")
        self.deck = GraphicDeck(self, self.content, DECK, 2, 1, self.side_width, self.place_height, "Friendly Deck", "white", self.deck_name)
        self.exile = PilePlace(self, self.content, EXILE, 2, 2, self.side_width, self.place_height, "Friendly Exile")
        self.dict_places = {"Opposing Field": self.opposing_field, "Friendly Field": self.friendly_field, "Friendly Hand": self.hand, "Opposing Team Infos": self.opposing_box, "Infos": self.infos, "Friendly Bench": self.bench.pile, "Friendly Hospital": self.hospital.pile, "Friendly Deck": self.deck, "Friendly Exile": self.exile.pile,
                            "Opposing Deck": self.opposing_box, **{pile.place_name: pile for pile in self.opposing_box.piles}}
        when_resized(self.content, self.resize_board)
        
    def act_on(self, instruction):
        self.apply_instruction(instruction)
        self.refresh_rings()
        self.infos.refresh_button()
        self.opposing_field.refresh_totals()
        self.friendly_field.refresh_totals()

    def apply_instruction(self, instruction):
        if instruction["action"] == "mulligan":
            self.mulliganing = True
            self.mulligan_selection = []
            self.show_opposing_preview(instruction["opposing_cards"])
            self.show_message("Click the cards you want to shuffle back into your deck, then click \"End mulligan\". The top row shows some cards of your opponent's deck.")
        if instruction["action"] == "deck_refused":
            messagebox.showerror("Deck refused", instruction["reason"], parent=self.root)
            self.choose_deck()
            self.deck.show_name(self.deck_name)
        if instruction["action"] == "message":
            self.show_message(instruction["text"], instruction.get("source"), instruction.get("context", ""))
        if instruction["action"] == "event":
            self.banner.add_event(instruction["text"])
        if instruction["action"] == "interact":
            self.interactive = True
            self.infos.refresh_button()  # before the glow, which needs the enabled color
            if self.active_player == self.player:
                self.infos.button_glow.start(GLOW_COLOR["turn"], duration_ms=2400, times=3)
        if instruction["action"] == "dont_interact":
            self.interactive = False
            for card in self.hand:
                card.playable = False
        if instruction["action"] == "playable":
            for card in self.hand:
                card.playable = card.number in instruction["numbers"]
        if instruction["action"] == "combat":
            for data in instruction["cards"]:
                self.dict_places[data["place"]][data["number"]].flash_border()
        if instruction["action"] == "injured":
            for data in instruction["cards"]:
                self.dict_places[data["place"]][data["number"]].glow.start(GLOW_COLOR["loss"], duration_ms=INJURY_MS, stay=True)
            self.pause_ms = INJURY_MS
        if instruction["action"] == "gear_equipped":
            self.dict_places[instruction["place"]][instruction["number"]].glow.start(GLOW_COLOR["gear"])
        if instruction["action"] == "draw":
            self.deck.glow.start(GLOW_COLOR["draw"])
        if instruction["action"] == "move":
            card = self.dict_places[instruction["place"]][instruction["number"]]
            card.move_to(self.dict_places[instruction["new_place"]])
        if instruction["action"] == "create":
            card = self.display_card_from_data(instruction["card"])
            card.add_gameboard(self)
            card.move_to(self.dict_places[instruction["place"]])
        if instruction["action"] == "tactic_played":
            card = self.display_card_from_data(instruction["card"])
            card.add_gameboard(self)
            self.last_tactics["Friendly" if instruction["player"] == self.player else "Opposing"].show(card)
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
        if instruction["action"] == "pile":
            self.dict_places[instruction["place"]].set_cards(instruction["list"])
        if instruction["action"] == "choose_card":
            self.picking_card = True
            self.dict_places[instruction["place"]].choose_card(instruction["list"], instruction["select_for"], instruction["purpose"], instruction["chosen"])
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
            self.active_player = instruction["active_player"]
            self.round = instruction["round"]
            self.turn = instruction["turn"]
            if self.turn != "LC":  # both play then
                playing_first = self.turn == "1st"
                self.first_player = self.active_player if playing_first else {"Player 1": "Player 2", "Player 2": "Player 1"}[self.active_player]
            self.infos.refresh_turn()
        if instruction["action"] == "update_thinking":
            self.infos.display_thinking.set(f"Thinking: {instruction['thinking'][0]}/{instruction['thinking'][1]}")
        if instruction["action"] == "update_score":
            if self.player == "Player 1":
                self.infos.update_scores(instruction["P1_score"], instruction["P2_score"])
            else:
                self.infos.update_scores(instruction["P2_score"], instruction["P1_score"])
        if instruction["action"] == "ask_for_target":
            self.target_request = (instruction["tag"], instruction["place"], instruction["have_to_select"], instruction.get("button", "Cancel"))
            self.targeting = True
            self.target_cards = [self.dict_places[place][number] for place, numbers in instruction["targets"].items() for number in numbers]
            self.show_message(instruction.get("message", "Choose a target"), instruction.get("source"), instruction.get("context", ""))
        if instruction["action"] == "ask_for_position":
            self.position_request = (instruction["place"], instruction["number"])
            self.choosing_position = True
        if instruction["action"] == "deck_size":
            self.dict_places[instruction["place"]].display_size.set(instruction["size"])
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
            return DisplayPlayerGear(data["ID"], data["name"], data["rare"], data["cost"], data["attack"], data["defense"], data["descript"], data["type"], data["position"], data["base_attack"], data["base_defense"])
        return DisplayCard(data["ID"], data["name"], data["rare"], data["cost"], data["descript"], data["type"], data["position"])

    def game_over_screen(self, result):
        self.interactive = False
        self.game_over = True
        if result["winner"] == self.player:
            title = "You win!"
        else:
            title = "You lose..."
        own = result["P1_score"] if self.player == "Player 1" else result["P2_score"]
        opp = result["P2_score"] if self.player == "Player 1" else result["P1_score"]
        if result["gave_up"]:
            who = "Your opponent" if result["winner"] == self.player else "You"
            ending = f"{who} gave up in round {result['round']}"
        else:
            ending = f"After round {result['round']}"
        popup = Toplevel(self.root)
        popup.title("Game Over")
        self.open_window(popup)

        def ask_rematch():
            self.rematch = True
            self.root.quit()

        Label(popup, text=title, font=("Arial", 28, "bold")).grid(row=0, column=0, columnspan=2, padx=40, pady=(30, 10))
        Label(popup, text=f"Final score: {own} - {opp}", font=("Arial", 16)).grid(row=1, column=0, columnspan=2, padx=40, pady=5)
        Label(popup, text=ending, font=("Arial", 12)).grid(row=2, column=0, columnspan=2, padx=40, pady=5)
        Button(popup, text="Rematch", command=ask_rematch, font=("Arial", 12)).grid(row=3, column=0, pady=(10, 30))
        Button(popup, text="Quit", command=self.root.quit, font=("Arial", 12)).grid(row=3, column=1, pady=(10, 30))

    def send(self, instruction):
        self.connection.send(instruction)
