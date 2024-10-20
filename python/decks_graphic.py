from tkinter import *
from all_cards import dict_wildlife, dict_historical, dict_fantasy, dict_futuristic, dict_monstruous
import numpy as np
from defs import Player, Tactic, Gear

dict_dicts = {"Wildlife": dict_wildlife, "Historical": dict_historical, "Fantasy": dict_fantasy, "Futuristic": dict_futuristic, "Monstruous": dict_monstruous}

class DeckSelectionApp:
    def __init__(self, root, main, secondary, splash):
        self.root = root
        self.root.title("Deck Selection")
        self.selected_cards = []
        self.create_widgets(main, secondary, splash)

    def create_widgets(self, main, secondary, splash):
        self.card_frames = []
        self.all_cards = list(dict_dicts[main].values())
        print(self.all_cards)

        self.card_display_frame = Frame(self.root, borderwidth=2, relief="groove")
        self.card_display_frame.grid(row=0, column=0, columnspan=7, rowspan=(len(self.all_cards) // 5), padx=10, pady=10, sticky=N+S+E+W)

        for i, card in enumerate(self.all_cards):
            card.tkinter_display(self.card_display_frame)

        self.selected_listbox = Listbox(self.root)
        self.selected_listbox.grid(row=0, column=7, sticky=N+S+E+W)

        # Configure grid weights to make the listboxes expand with the window
        for i in range(5):
            self.root.grid_columnconfigure(i, weight=1)
        for i in range((len(self.all_cards) // 5) + 2):
            self.root.grid_rowconfigure(i, weight=1)

    def add_card_to_deck(self, card):
        if card not in self.selected_cards:
            self.selected_cards.append(card)
            self.update_selected_listbox()

    def update_selected_listbox(self):
        self.selected_listbox.delete(0, END)
        for card in self.selected_cards:
            self.selected_listbox.insert(END, card)

if __name__ == "__main__":
    root = Tk()
    app = DeckSelectionApp(root, "Wildlife", "Historical", "Monstruous")
    root.mainloop()