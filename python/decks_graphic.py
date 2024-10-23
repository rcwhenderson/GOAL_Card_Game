from tkinter import *
from tkinter import ttk
from all_cards import dict_wildlife, dict_historical, dict_fantasy, dict_futuristic, dict_monstruous
import numpy as np
from defs import Player, Tactic, Gear, rare, pos, ID, step, configure_style, Game, summon, friendly, dict_ID_color, dict_pos_color, dict_rare_color
from card_tools import get_curr_screen_geometry
import json

dict_dicts = {ID.wildlife: dict_wildlife, ID.historical: dict_historical, ID.fantasy: dict_fantasy, ID.futuristic: dict_futuristic, ID.monstruous: dict_monstruous}


class DeckSelectionApp:
    def __init__(self, root, main, secondary, splash, loaded_deck = None):
        self.screen_width, self.screen_height, self.x_offset, self.y_offset = get_curr_screen_geometry()
        self.card_width = 150/1536*self.screen_width
        self.card_height = 220/864*self.screen_height
        self.hand_width = 1150/1536*self.screen_width
        self.hand_height = 240/864*self.screen_height
        self.root = root
        self.root.title("Deck Selection")
        self.selected_cards = []
        self.deck_selection = True
        self.create_widgets(main, secondary, splash)
        self.main = main
        self.secondary = secondary
        self.splash = splash
        self.suffix = "_" + self.main[0:2] + self.secondary[0:2] + self.splash[0:2]
        if not loaded_deck == None:
            if loaded_deck.endswith(self.suffix):
                self.load_deck(loaded_deck)

    def load_deck(self, deck_name):
        with open("/home/henderson/Documents/GOAL_Card_Game/decks.json", "r") as file:
            all_decks = json.load(file)
        if not any(deck["name"] == deck_name for deck in all_decks):
            print("Deck not found")
            return
        deck_data = [deck for deck in all_decks if deck["name"] == deck_name][0]
        for card_name in deck_data["cards"]:
            card = dict_dicts[card_name[0]][card_name[1]]()
            self.selected_cards.append(card)
        self.update_selected_treeview()
        self.deck_name_entry.insert(0, deck_name[:-len(self.suffix)])

    def create_widgets(self, main, secondary, splash):
        main_cards_tocall = list(dict_dicts[main].values())
        self.main_cards = [card() for card in main_cards_tocall]
        self.main_cards.sort(key=lambda card: (card.cost, card.name))
        secondary_cards_tocall = list(dict_dicts[secondary].values())
        self.secondary_cards = [card() for card in secondary_cards_tocall]
        self.secondary_cards.sort(key=lambda card: (card.cost, card.name))
        splash_cards_tocall = list(dict_dicts[splash].values())
        self.splash_cards = [card() for card in splash_cards_tocall]
        self.splash_cards.sort(key=lambda card: (card.cost, card.name))

        for card in self.main_cards:
            card.game = self
            card.importance = "main"
        for card in self.secondary_cards:
            card.game = self
            card.importance = "secondary"
        for card in self.splash_cards:
            card.game = self
            card.importance = "splash"

        self.card_display_frame = Frame(self.root, borderwidth=2, relief="groove")
        self.card_display_frame.grid(row=0, column=0, columnspan=7, padx=10, pady=10, sticky=N+S+E+W)

        self.canvas_main = Canvas(self.card_display_frame, width=self.hand_width, height=self.hand_height)
        self.scrollbar_main = Scrollbar(self.card_display_frame, orient=HORIZONTAL, command=self.canvas_main.xview)
        self.scrollable_frame_main = Frame(self.canvas_main, width=self.hand_width, height=self.hand_height)

        self.scrollable_frame_main.bind(
            "<Configure>",
            lambda e: self.canvas_main.configure(
            scrollregion=self.canvas_main.bbox("all")
            )
        )

        self.canvas_main.create_window((0, 0), window=self.scrollable_frame_main, anchor="nw")
        self.canvas_main.configure(xscrollcommand=self.scrollbar_main.set)

        self.canvas_main.grid(row=0, column=0, sticky=N+S+E+W)
        self.scrollbar_main.grid(row=1, column=0, sticky=N+S+E+W)

        for i, card in enumerate(self.main_cards):
            card.tkinter_display(self.scrollable_frame_main)
            card.graphic.grid(row=0, column=i, sticky=(N, S, E, W))

        self.canvas_secondary = Canvas(self.card_display_frame, width=self.hand_width, height=self.hand_height)
        self.scrollbar_secondary = Scrollbar(self.card_display_frame, orient=HORIZONTAL, command=self.canvas_secondary.xview)
        self.scrollable_frame_secondary = Frame(self.canvas_secondary, width=self.hand_width, height=self.hand_height)

        self.scrollable_frame_secondary.bind(
            "<Configure>",
            lambda e: self.canvas_secondary.configure(
            scrollregion=self.canvas_secondary.bbox("all")
            )
        )

        self.canvas_secondary.create_window((0, 0), window=self.scrollable_frame_secondary, anchor="nw")
        self.canvas_secondary.configure(xscrollcommand=self.scrollbar_secondary.set)

        self.canvas_secondary.grid(row=2, column=0, sticky=N+S+E+W)
        self.scrollbar_secondary.grid(row=3, column=0, sticky=N+S+E+W)

        for i, card in enumerate(self.secondary_cards):
            card.tkinter_display(self.scrollable_frame_secondary)
            card.graphic.grid(row=0, column=i, sticky=(N, S, E, W))

        self.canvas_splash = Canvas(self.card_display_frame, width=self.hand_width, height=self.hand_height)
        self.scrollbar_splash = Scrollbar(self.card_display_frame, orient=HORIZONTAL, command=self.canvas_splash.xview)
        self.scrollable_frame_splash = Frame(self.canvas_splash, width=self.hand_width, height=self.hand_height)

        self.scrollable_frame_splash.bind(
            "<Configure>",
            lambda e: self.canvas_splash.configure(
            scrollregion=self.canvas_splash.bbox("all")
            )
        )

        self.canvas_splash.create_window((0, 0), window=self.scrollable_frame_splash, anchor="nw")
        self.canvas_splash.configure(xscrollcommand=self.scrollbar_splash.set)

        self.canvas_splash.grid(row=4, column=0, sticky=N+S+E+W)
        self.scrollbar_splash.grid(row=5, column=0, sticky=N+S+E+W)

        for i, card in enumerate(self.splash_cards):
            card.tkinter_display(self.scrollable_frame_splash)
            card.graphic.grid(row=0, column=i, sticky=(N, S, E, W))

        self.selected_treeview = ttk.Treeview(self.root, columns=("Name", "Cost"), show="headings")
        self.selected_treeview.heading("Name", text="Name")
        self.selected_treeview.heading("Cost", text="Cost")
        self.selected_treeview.column("Cost", anchor=CENTER)
        self.selected_treeview.grid(row=0, column=7, rowspan=6, sticky=N+S+E+W)
        self.selected_treeview.bind("<Double-Button-1>", self.remove_selected_card)

        # Add text entry for deck name
        self.deck_name_entry = Entry(self.root)
        self.deck_name_entry.grid(row=6, column=0, columnspan=6, sticky=N+S+E+W)

        # Add button to save deck
        self.save_deck_button = Button(self.root, text="Save Deck", command=self.save_deck)
        self.save_deck_button.grid(row=6, column=6, columnspan=2, sticky=N+S+E+W)

        # Configure grid weights to make the listboxes expand with the window
        for i in range(8):
            self.root.grid_columnconfigure(i, weight=1)
        for i in range(7):
            self.root.grid_rowconfigure(i, weight=1)

    def update_selected_treeview(self):
        for item in self.selected_treeview.get_children():
            self.selected_treeview.delete(item)
        self.selected_cards.sort(key=lambda card: (card.cost, card.name))
        for card in self.selected_cards:
            self.selected_treeview.insert("", "end", values=(card.name, card.cost))
            self.selected_treeview.tag_configure(dict_ID_color[card.ID], background=dict_ID_color[card.ID])
            self.selected_treeview.item(self.selected_treeview.get_children()[-1], tags=(dict_ID_color[card.ID],))

    def remove_selected_card(self, event=None):
        selected_item = self.selected_treeview.selection()
        if selected_item:
            selected_index = self.selected_treeview.index(selected_item)
            del self.selected_cards[selected_index]
            self.update_selected_treeview()

    def save_deck(self):
        if len(self.selected_cards) == 30:
            deck_name = self.deck_name_entry.get().strip()
            if not deck_name:
                print("Deck name cannot be empty")
                return  # Do nothing if the deck name is empty

            deck = []
            for card in self.selected_cards:
                deck.append((card.ID, card.name))

            deck_data = {
                "name": f"{deck_name}{self.suffix}",
                "cards": deck
            }

            try:
                with open("/home/henderson/Documents/GOAL_Card_Game/decks.json", "r") as file:
                    all_decks = json.load(file)
            except FileNotFoundError:
                all_decks = []

            # Check if a deck with the same name already exists
            for existing_deck in all_decks:
                if existing_deck["name"] == deck_data["name"]:
                    all_decks.remove(existing_deck)

            all_decks.append(deck_data)

            with open("/home/henderson/Documents/GOAL_Card_Game/decks.json", "w") as file:
                json.dump(all_decks, file, indent=4)

            self.selected_cards.clear()
            self.update_selected_treeview()
            self.deck_name_entry.delete(0, END)

        else:
            print("Deck must contain 30 cards")

if __name__ == "__main__":
    root = Tk()
    configure_style(ttk.Style())
    # app = DeckSelectionApp(root, ID.wildlife, ID.monstruous, ID.historical)
    # app = DeckSelectionApp(root, ID.monstruous, ID.historical, ID.wildlife)
    app = DeckSelectionApp(root, ID.futuristic, ID.fantasy, ID.monstruous, loaded_deck="Control_FUFAMO")
    root.mainloop()
