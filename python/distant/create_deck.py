from tkinter import *
from tkinter import ttk, messagebox
from define_cards import dict_wildlife, dict_historical, dict_fantasy, dict_futuristic, dict_monstrous, TOKENS
import numpy as np
from tools import ID, dict_ID_dark, initialize, when_resized, CARDS_PER_IMPORTANCE, DISABLED, ERROR, SUCCESS
from gameboard import Gameboard
from decks import DECKS_FILE, load_decks
import json

dict_abrev = {"WI": ID.wildlife, "HI": ID.historical, "FA": ID.fantasy, "FU": ID.futuristic, "MO": ID.monstrous}
dict_dicts = {ID.wildlife: dict_wildlife, ID.historical: dict_historical, ID.fantasy: dict_fantasy, ID.futuristic: dict_futuristic, ID.monstrous: dict_monstrous}

class DeckSelectionApp:
    def __init__(self, loaded_deck=None):
        root, content, screen_width, screen_height = initialize()
        self.Gameboard = Gameboard(root, content, screen_width, screen_height, None, "Player 1", deck_app=self)
        self.hand_width = 1100 / 1536 * screen_width
        self.hand_height = 210 / 864 * screen_height
        self.root = root
        self.root.title("Deck Selection")
        self.selected_cards = []
        self.deck_selection = True
        self.main = None
        self.secondary = None
        self.splash = None
        self.card_display_frame = None
        self.counters = None
        self.create_initial_widgets()
        self.loaded_deck = loaded_deck

    def create_initial_widgets(self):
        self.main_button = Button(self.root, text="Select Main Deck", command=self.select_main_deck)
        self.main_button.grid(row=0, column=0, padx=5, pady=5)

        self.secondary_button = Button(self.root, text="Select Secondary Deck", command=self.select_secondary_deck)
        self.secondary_button.grid(row=0, column=1, padx=5, pady=5)

        self.splash_button = Button(self.root, text="Select Splash Deck", command=self.select_splash_deck)
        self.splash_button.grid(row=0, column=2, padx=5, pady=5)

        self.main_label = Label(self.root, text="Main: NONE")
        self.main_label.grid(row=1, column=0, padx=5, pady=5)

        self.secondary_label = Label(self.root, text="Secondary: NONE")
        self.secondary_label.grid(row=1, column=1, padx=5, pady=5)

        self.splash_label = Label(self.root, text="Splash: NONE")
        self.splash_label.grid(row=1, column=2, padx=5, pady=5)

        self.load_deck_button = Button(self.root, text="Load Deck", command=self.choose_deck_to_load)
        self.load_deck_button.grid(row=2, column=0, columnspan=2, padx=5, pady=5, sticky=N + S + E + W)

        self.delete_deck_button = Button(self.root, text="Delete Deck", command=self.choose_deck_to_delete, background=DISABLED)
        self.delete_deck_button.grid(row=2, column=2, padx=5, pady=5, sticky=N + S + E + W)

        self.load_deck_message = Label(self.root, text="", fg=ERROR, wraplength=600, justify=LEFT)
        self.load_deck_message.grid(row=2, column=3, columnspan=4, padx=5, pady=5, sticky=W)

    def select_main_deck(self):
        self.main = self.choose_ID("Select Main ID")
        self.main_label.config(text=f"Main: {self.main}")
        self.check_all_decks_selected()

    def select_secondary_deck(self):
        self.secondary = self.choose_ID("Select Secondary ID")
        self.secondary_label.config(text=f"Secondary: {self.secondary}")
        self.check_all_decks_selected()

    def select_splash_deck(self):
        self.splash = self.choose_ID("Select Splash ID")
        self.splash_label.config(text=f"Splash: {self.splash}")
        self.check_all_decks_selected()

    def choose_ID(self, title):
        self.deck_selection_window = Toplevel(self.root)
        self.deck_selection_window.title(title)

        self.deck_treeview = ttk.Treeview(self.deck_selection_window, columns=("ID"), show="headings")
        self.deck_treeview.heading("ID", text="ID")
        self.deck_treeview.column("ID", width=150)

        for id in dict_dicts.keys():
            if id not in {self.main, self.secondary, self.splash}:
                self.deck_treeview.insert("", "end", values=id)
                self.deck_treeview.tag_configure(dict_ID_dark[id], background=dict_ID_dark[id], foreground="white")
                self.deck_treeview.item(self.deck_treeview.get_children()[-1], tags=(dict_ID_dark[id],))

        self.deck_treeview.grid(row=0, column=0, columnspan=2, padx=5, pady=5, sticky=N + S + E + W)

        select_button = Button(self.deck_selection_window, text="Select", command=self.confirm_deck_selection)
        select_button.grid(row=1, column=0, columnspan=2, padx=5, pady=5, sticky=N + S + E + W)

        self.deck_treeview.bind("<Double-1>", lambda event: self.confirm_deck_selection())

        self.deck_selection_window.transient(self.root)
        self.deck_selection_window.grab_set()
        self.root.wait_window(self.deck_selection_window)

        return self.selected_ID

    def confirm_deck_selection(self):
        selected_item = self.deck_treeview.selection()
        if selected_item:
            self.selected_ID = self.deck_treeview.item(selected_item, "values")[0]
            self.deck_selection_window.destroy()

    def check_all_decks_selected(self):
        if self.main and self.secondary and self.splash:
            self.suffix = "_" + self.main[0:2] + self.secondary[0:2] + self.splash[0:2]
            self.create_widgets(self.main, self.secondary, self.splash)
            self.selected_cards.clear()
            self.update_selected_treeview()

    def load_deck(self, deck_data):
        for card_name in deck_data["cards"]:
            card = dict_dicts[card_name[0]][card_name[1]]().display_card()  # like the cards clicked in the window
            self.selected_cards.append(card)
        self.update_selected_treeview()
        self.deck_name_entry.insert(0, deck_data["name"][:-len(self.suffix)])

    def loading_problem(self, name, cards):
        """Why this deck can't be opened here, or None. Decks that break the rules can: to fix them."""
        suffix = name[-7:]  # like _WIMOHI: main, secondary and splash identities
        if len(suffix) != 7 or suffix[0] != "_" or any(suffix[i:i + 2] not in dict_abrev for i in (1, 3, 5)):
            return f"{name} doesn't end in a valid code like _WIMOHI"
        for identity, card_name in cards:
            if card_name not in dict_dicts.get(identity, {}):
                return f"Unknown card: {card_name}"
        return None

    def choose_deck_to_load(self):
        """Load a deck picked in the list of saved decks, like at the start of a game."""
        deck = self.Gameboard.ask_for_deck("Load", self.loading_problem)
        if deck is None:
            return
        suffix = deck["name"][-7:]
        self.show_message("")
        self.main = dict_abrev[suffix[1:3]]
        self.secondary = dict_abrev[suffix[3:5]]
        self.splash = dict_abrev[suffix[5:7]]
        self.main_label.config(text=f"Main: {self.main}")
        self.secondary_label.config(text=f"Secondary: {self.secondary}")
        self.splash_label.config(text=f"Splash: {self.splash}")
        self.check_all_decks_selected()
        self.load_deck(deck)

    def create_widgets(self, main, secondary, splash):
        def deck_cards(identity):  # tokens can't be put in a deck
            cards = [card() for name, card in dict_dicts[identity].items() if name not in TOKENS]
            return sorted(cards, key=lambda card: (card.cost, card.name))
        self.main_cards = deck_cards(main)
        self.secondary_cards = deck_cards(secondary)
        self.splash_cards = deck_cards(splash)

        if self.card_display_frame != None:
            self.card_display_frame.destroy()  # the identities were changed
        self.display_cards = []
        self.card_display_frame = Frame(self.root, borderwidth=0)
        self.card_display_frame.grid_columnconfigure(0, weight=1)
        for row in (0, 2, 4):  # the three canvases, with their scrollbars in between
            self.card_display_frame.grid_rowconfigure(row, weight=1, uniform="canvases")
        self.card_display_frame.grid(row=1, column=0, columnspan=7, padx=5, pady=5, sticky=N + S + E + W)

        self.canvas_main = Canvas(self.card_display_frame, highlightthickness=0, width=self.hand_width, height=self.hand_height)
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

        self.canvas_main.grid(row=0, column=0, sticky=N + S + E + W)
        self.scrollbar_main.grid(row=1, column=0, sticky=N + S + E + W)

        for i, card in enumerate(self.main_cards):
            display_card = card.display_card()
            display_card.add_gameboard(self.Gameboard)
            display_card.tkinter_display(self.scrollable_frame_main)
            display_card.graphic.grid(row=0, column=i, sticky=(N, S, E, W))
            display_card.importance = "main"
            self.display_cards.append(display_card)

        self.canvas_secondary = Canvas(self.card_display_frame, highlightthickness=0, width=self.hand_width, height=self.hand_height)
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

        self.canvas_secondary.grid(row=2, column=0, sticky=N + S + E + W)
        self.scrollbar_secondary.grid(row=3, column=0, sticky=N + S + E + W)

        for i, card in enumerate(self.secondary_cards):
            display_card = card.display_card()
            display_card.add_gameboard(self.Gameboard)
            display_card.tkinter_display(self.scrollable_frame_secondary)
            display_card.graphic.grid(row=0, column=i, sticky=(N, S, E, W))
            display_card.importance = "secondary"
            self.display_cards.append(display_card)

        self.canvas_splash = Canvas(self.card_display_frame, highlightthickness=0, width=self.hand_width, height=self.hand_height)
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

        self.canvas_splash.grid(row=4, column=0, sticky=N + S + E + W)
        self.scrollbar_splash.grid(row=5, column=0, sticky=N + S + E + W)

        for i, card in enumerate(self.splash_cards):
            display_card = card.display_card()
            display_card.add_gameboard(self.Gameboard)
            display_card.tkinter_display(self.scrollable_frame_splash)
            display_card.graphic.grid(row=0, column=i, sticky=(N, S, E, W))
            display_card.importance = "splash"
            self.display_cards.append(display_card)

        self.selected_treeview = ttk.Treeview(self.root, columns=("Name", "Cost"), show="headings")
        self.selected_treeview.heading("Name", text="Name")
        self.selected_treeview.heading("Cost", text="Cost")
        self.selected_treeview.column("Cost", anchor=CENTER)
        self.selected_treeview.grid(row=1, column=7, rowspan=6, sticky=N + S + E + W)
        self.selected_treeview.bind("<Double-Button-1>", self.remove_selected_card)

        self.create_counters()

        # Add text entry for deck name
        self.deck_name_entry = Entry(self.root)
        self.deck_name_entry.grid(row=7, column=0, columnspan=6, sticky=N + S + E + W)

        # Add button to save deck
        self.save_deck_button = Button(self.root, text="Save Deck", command=self.save_deck)
        self.save_deck_button.grid(row=7, column=6, columnspan=2, sticky=N + S + E + W)

        # Configure grid weights to make the listboxes expand with the window
        for i in range(8):
            self.root.grid_columnconfigure(i, weight=1)
        self.root.grid_rowconfigure(0, weight=0)
        self.root.grid_rowconfigure(1, weight=1)  # the cards take all the height they can
        self.root.minsize(900, 600)
        when_resized(self.canvas_main, self.resize_cards)

    def create_counters(self):
        """Above the selected cards: how many there are of each identity, and how many are needed."""
        if self.counters is not None:
            self.counters.destroy()  # the identities were changed
        self.counters = Frame(self.root)
        self.counters.grid(row=0, column=7, sticky=(N, S, E, W), pady=5)
        self.counter_labels = {}
        for column, name in enumerate((*CARDS_PER_IMPORTANCE, "total")):
            label = Label(self.counters, font=("Arial", 10, "bold"), foreground="white")
            if name != "total":
                label.configure(background=dict_ID_dark[getattr(self, name)])
            label.grid(row=0, column=column, sticky=(N, S, E, W), padx=2)
            self.counters.grid_columnconfigure(column, weight=1, uniform="counters")
            self.counter_labels[name] = label
        self.counters.grid_rowconfigure(0, weight=1)

    def update_counters(self):
        needed = {**CARDS_PER_IMPORTANCE, "total": sum(CARDS_PER_IMPORTANCE.values())}
        for name, label in self.counter_labels.items():
            if name == "total":
                title, count = "Total", len(self.selected_cards)
            else:
                identity = getattr(self, name)
                title, count = identity.capitalize(), sum(card.ID == identity for card in self.selected_cards)
            state = "complete" if count == needed[name] else f"{needed[name] - count} missing" if count < needed[name] else f"{count - needed[name]} too many"
            label.configure(text=f"{title}\n{count}/{needed[name]}\n{state}")

    def resize_cards(self, width, height):
        """Make the cards as high as the canvases, with their normal proportions."""
        board = self.Gameboard
        board.card_height = height
        board.card_width = round(height * board.normal_card_width / board.normal_card_height)
        board.scale_fonts()
        for card in self.display_cards:
            card.resize()

    def update_selected_treeview(self):
        for item in self.selected_treeview.get_children():
            self.selected_treeview.delete(item)
        self.update_counters()
        self.selected_cards.sort(key=lambda card: (card.cost.get(), card.name))
        for card in self.selected_cards:
            self.selected_treeview.insert("", "end", values=(card.name, card.cost.get()))
            self.selected_treeview.tag_configure(dict_ID_dark[card.ID], background=dict_ID_dark[card.ID], foreground="white")
            self.selected_treeview.item(self.selected_treeview.get_children()[-1], tags=(dict_ID_dark[card.ID],))

    def remove_selected_card(self, event=None):
        selected_item = self.selected_treeview.selection()
        if selected_item:
            selected_index = self.selected_treeview.index(selected_item)
            del self.selected_cards[selected_index]
            self.update_selected_treeview()

    def choose_deck_to_delete(self):
        """Remove a deck picked in the list of saved decks from the decks file, after asking to be sure."""
        deck = self.Gameboard.ask_for_deck("Delete", lambda name, cards: None)  # broken decks can go too
        if deck is None:
            return
        name = deck["name"]
        if not messagebox.askyesno("Delete deck", f"Delete {name}? This can't be undone.", icon="warning", parent=self.root):
            return
        all_decks = [saved for saved in load_decks() if saved["name"] != name]
        with open(DECKS_FILE, "w") as file:
            json.dump(all_decks, file, indent=4)
        self.show_message(f"{name} deleted", SUCCESS)

    def show_message(self, text, color=ERROR):
        self.load_deck_message.config(text=text, fg=color)

    def save_deck(self):
        if len(self.selected_cards) == 30:
            deck_name = self.deck_name_entry.get().strip()
            if not deck_name:
                self.show_message("Type a name for the deck, at the bottom of the window")
                return

            deck = []
            for card in self.selected_cards:
                deck.append((card.ID, card.name))

            deck_data = {
                "name": f"{deck_name}{self.suffix}",
                "cards": deck
            }

            all_decks = load_decks()

            # Check if a deck with the same name already exists
            for existing_deck in all_decks:
                if existing_deck["name"] == deck_data["name"]:
                    all_decks.remove(existing_deck)

            all_decks.append(deck_data)

            with open(DECKS_FILE, "w") as file:
                json.dump(all_decks, file, indent=4)

            self.selected_cards.clear()
            self.update_selected_treeview()
            self.deck_name_entry.delete(0, END)
            self.show_message(f"{deck_data['name']} saved", SUCCESS)

        else:
            self.show_message(f"A deck must have 30 cards: this one has {len(self.selected_cards)}")

def main():
    DeckSelectionApp().root.mainloop()

if __name__ == "__main__":
    main()
