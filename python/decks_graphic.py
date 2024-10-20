from tkinter import *
from all_cards import *
import numpy as np

class DeckSelectionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Deck Selection")
        
        self.all_cards = [Cool_Ant().name]  # Assuming all_cards is a list of card names
        self.selected_cards = []

        self.create_widgets()

    def create_widgets(self):
        self.card_listbox = Listbox(self.root, selectmode=MULTIPLE)
        for card in self.all_cards:
            self.card_listbox.insert(END, card)
        self.card_listbox.pack(side=LEFT, fill=BOTH, expand=True)

        self.select_button = Button(self.root, text="Select Cards", command=self.select_cards)
        self.select_button.pack(side=TOP)

        self.selected_listbox = Listbox(self.root)
        self.selected_listbox.pack(side=RIGHT, fill=BOTH, expand=True)

    def select_cards(self):
        selected_indices = self.card_listbox.curselection()
        self.selected_cards = [self.all_cards[i] for i in selected_indices]
        self.update_selected_listbox()

    def update_selected_listbox(self):
        self.selected_listbox.delete(0, END)
        for card in self.selected_cards:
            self.selected_listbox.insert(END, card)

if __name__ == "__main__":
    root = Tk()
    app = DeckSelectionApp(root)
    root.mainloop()