from tkinter import *
from tkinter import ttk
from all_cards import dict_wildlife, dict_historical, dict_fantasy, dict_futuristic, dict_monstruous
import numpy as np
from defs import Player, Tactic, Gear, rare, pos, ID, step, configure_style, Game, summon, friendly, dict_ID_color, dict_pos_color, dict_rare_color
from card_tools import get_curr_screen_geometry

dict_dicts = {ID.wildlife: dict_wildlife, ID.historical: dict_historical, ID.fantasy: dict_fantasy, ID.futuristic: dict_futuristic, ID.monstruous: dict_monstruous}

class DeckSelectionApp:
    def __init__(self, root, main, secondary, splash):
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

    def create_widgets(self, main, secondary, splash):
        self.main_cards = list(dict_dicts[main].values())
        self.secondary_cards = list(dict_dicts[secondary].values())
        self.splash_cards = list(dict_dicts[splash].values())

        for card in self.main_cards + self.secondary_cards + self.splash_cards:
            card.game = self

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

        self.selected_listbox = Listbox(self.root)
        self.selected_listbox.grid(row=0, column=7, rowspan=6, sticky=N+S+E+W)
        self.selected_listbox.bind("<Double-Button-1>", self.remove_selected_card)

        # Configure grid weights to make the listboxes expand with the window
        for i in range(8):
            self.root.grid_columnconfigure(i, weight=1)
        for i in range(6):
            self.root.grid_rowconfigure(i, weight=1)

    def update_selected_listbox(self):
        self.selected_listbox.delete(0, END)
        for i, card in enumerate(self.selected_cards):
            self.selected_listbox.insert(END, card.name)

    def remove_selected_card(self, event=None):
        selected_index = self.selected_listbox.curselection()
        if selected_index:
            selected_index = selected_index[0]
            del self.selected_cards[selected_index]
            self.update_selected_listbox()

if __name__ == "__main__":
    root = Tk()
    configure_style(ttk.Style())
    app = DeckSelectionApp(root, ID.wildlife, ID.historical, ID.monstruous)
    root.mainloop()
