"""Decks shown on the colors of their three identities."""
from tkinter import Canvas
from animations import mix_colors
from decks import N_IDENTITIES, deck_identities
from tools import CARDS_PER_IMPORTANCE, CLICK, DECK, HAND, dict_ID_dark, scaled_font


def draw_bands(canvas, identities, left, top, width, height, stacked=False, mix=None):
    """One band per identity, as large as its part of the deck: main, secondary, then splash.
    stacked: from top to bottom instead of left to right. mix: (color, factor) to blend with them."""
    if len(identities) == N_IDENTITIES and all(identity in dict_ID_dark for identity in identities):
        colors, shares = [dict_ID_dark[identity] for identity in identities], CARDS_PER_IMPORTANCE.values()
    else:
        colors, shares = [DECK], [1]  # no deck yet, or one that breaks the rules
    start = 0
    for color, share in zip(colors, shares):
        end = start + share / sum(shares)
        if mix is not None:
            color = mix_colors(canvas, color, *mix)
        if stacked:
            box = left, top + start * height, left + width, top + end * height
        else:
            box = left + start * width, top, left + end * width, top + height
        canvas.create_rectangle(*box, fill=color, outline="")
        start = end


class DeckPicker(Canvas):
    """List of decks to pick one from. A Listbox can't do it: it only has one color per line."""
    ROW_HEIGHT, WIDTH, MAX_ROWS = 34, 320, 15

    def __init__(self, parent, decks, on_submit):
        self.decks = [(deck["name"], deck_identities(deck["cards"])) for deck in decks]
        self.selected = 0 if decks else None
        rows = min(max(len(decks), 3), self.MAX_ROWS)
        super().__init__(parent, width=self.WIDTH, height=rows * self.ROW_HEIGHT, background=HAND, highlightthickness=0,
                         yscrollincrement=self.ROW_HEIGHT, takefocus=True)
        self.bind("<Configure>", lambda event: self.draw())
        self.bind("<Button-1>", self.click)
        self.bind("<Double-Button-1>", lambda event: on_submit() if self.click(event) else None)
        self.bind("<Return>", lambda event: on_submit())
        self.bind("<Up>", lambda event: self.move(-1))
        self.bind("<Down>", lambda event: self.move(1))
        self.bind("<MouseWheel>", lambda event: self.yview_scroll(-1 if event.delta > 0 else 1, "units"))
        self.bind("<Button-4>", lambda event: self.yview_scroll(-1, "units"))  # mouse wheel on Linux
        self.bind("<Button-5>", lambda event: self.yview_scroll(1, "units"))

    def draw(self):
        width = self.winfo_width()
        self.delete("all")
        for i, (name, identities) in enumerate(self.decks):
            top = i * self.ROW_HEIGHT
            draw_bands(self, identities, 3, top + 3, width - 6, self.ROW_HEIGHT - 6)
            self.create_text(14, top + self.ROW_HEIGHT / 2, text=name, anchor="w", fill="white", font=("Arial", 12, "bold"))
            if i == self.selected:
                self.create_rectangle(2, top + 2, width - 3, top + self.ROW_HEIGHT - 3, outline=CLICK, width=3)
        self.configure(scrollregion=(0, 0, width, max(len(self.decks) * self.ROW_HEIGHT, self.winfo_height())))

    def click(self, event):
        """Returns whether there is a deck there."""
        self.focus_set()
        index = int(self.canvasy(event.y) // self.ROW_HEIGHT)
        if not 0 <= index < len(self.decks):
            return False
        self.selected = index
        self.draw()
        return True

    def move(self, step):
        if self.selected is None:
            return
        self.selected = min(max(self.selected + step, 0), len(self.decks) - 1)
        self.draw()
        first = round(self.canvasy(0) / self.ROW_HEIGHT)
        visible = max(self.winfo_height() // self.ROW_HEIGHT, 1)
        if self.selected < first:
            self.yview_scroll(self.selected - first, "units")
        elif self.selected >= first + visible:
            self.yview_scroll(self.selected - first - visible + 1, "units")


class DeckBack(Canvas):
    """The deck on the board: title, name and number of cards left, on the colors of the deck."""
    def __init__(self, parent, title, name, identities, size):
        super().__init__(parent, width=1, height=1, highlightthickness=0)
        self.title, self.name, self.identities, self.size = title, name, identities, size  # size: an IntVar
        self.mix = None
        self.bind("<Configure>", lambda event: self.draw())
        size.trace_add("write", lambda *_: self.draw())

    def show_deck(self, name, identities):
        self.name, self.identities = name, identities
        self.draw()

    def draw(self):
        width, height = self.winfo_width(), self.winfo_height()
        self.delete("all")
        draw_bands(self, self.identities, 0, 0, width, height, stacked=True, mix=self.mix)
        for y, text, font in ((0.12, self.title, scaled_font(10)), (0.33, self.name, scaled_font(12, "bold")),
                              (0.7, self.size.get(), scaled_font(30, "bold"))):
            # Long names continue on the next line
            self.create_text(width / 2, y * height, text=text, fill="white", font=font, width=max(width - 12, 1), justify="center")
