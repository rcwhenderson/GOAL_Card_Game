"""The deck builder: the cards of all identities on the left, the deck being made on the right.

Cards can be added and roles (main, secondary, splash) changed in any order. Colors tell what is
wrong with the deck meanwhile, and only a deck that follows the rules can be saved.
"""
from collections import Counter
from tkinter import *
from tkinter.font import Font
from decks import (DECKS_FILE, DECK_SIZE, MAX_COPIES, deck_identities, deck_problem, dict_identities, load_decks, remove_codes,
                   write_json)
from define_cards import TOKENS
from dialogs import ask
from gameboard import Gameboard
from tools import (CARDS_PER_IMPORTANCE, CLICK, ERROR, HAND, OWN, SUCCESS, dict_ID_dark, enable_button, initialize,
                   when_resized)

ROLES = tuple(CARDS_PER_IMPORTANCE)  # main, secondary, splash

TOO_MANY, NOT_ENOUGH = "#FF6B5E", "#FFB13D"
VISIBLE_ROWS = 3  # identities seen at once, the others being reached with the scrollbar
MIN_ROW_HEIGHT = 190
STEPS_PER_ROW = 3  # steps of the mouse wheel to go to the next identity


def maximize(root):
    try:
        root.state("zoomed")  # Windows and Mac
    except TclError:
        root.attributes("-zoomed", True)  # Linux


def difference_color(count, needed):
    """None if there are as many cards as needed."""
    return TOO_MANY if count > needed else NOT_ENOUGH if count < needed else None


def difference_text(count, needed):
    return "complete" if count == needed else f"{needed - count} missing" if count < needed else f"{count - needed} too many"


class IdentityRow:
    """All the cards of an identity, on one line that scrolls sideways."""
    def __init__(self, parent, identity, board):
        self.identity = identity
        self.frame = Frame(parent)
        self.frame.grid_columnconfigure(0, weight=1)
        self.title = Label(self.frame, font=("Arial", 11, "bold"), background=dict_ID_dark[identity], anchor="w", padx=8)
        self.title.grid(row=0, column=0, sticky=(E, W))
        self.canvas = Canvas(self.frame, highlightthickness=0, height=1)
        self.canvas.grid(row=1, column=0, sticky=(E, W))
        self.scrollbar = Scrollbar(self.frame, orient=HORIZONTAL, command=self.canvas.xview)
        self.scrollbar.grid(row=2, column=0, sticky=(E, W))
        self.canvas.configure(xscrollcommand=self.scrollbar.set)
        inside = Frame(self.canvas)
        self.canvas.create_window((0, 0), window=inside, anchor="nw")
        inside.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))

        cards = [card() for name, card in dict_identities[identity].items() if name not in TOKENS]
        self.display_cards = []
        for column, card in enumerate(sorted(cards, key=lambda card: (card.cost, card.name))):
            display_card = card.display_card()
            display_card.add_gameboard(board)
            display_card.tkinter_display(inside)
            display_card.graphic.grid(row=0, column=column)
            # The mouse wheel is for the window, not for the text of the card
            text = display_card.description_wdg
            text.bindtags([tag for tag in text.bindtags() if tag != "Text"])
            self.display_cards.append(display_card)

    def card_height(self, row_height):
        return row_height - self.title.winfo_reqheight() - self.scrollbar.winfo_reqheight()


class DeckList(Frame):
    """The cards of the deck, one per line, with a colored cell on the right of those that are a problem.
    A Treeview can't do it: it only has one color per line."""
    COST_WIDTH, STATUS_WIDTH, TYPE_WIDTH = 50, 62, 80

    def __init__(self, parent, on_remove):
        super().__init__(parent, background=HAND)
        self.on_remove = on_remove
        self.rows = []
        self.font = Font(family="Arial", size=10)
        self.bold = Font(family="Arial", size=10, weight="bold")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self.header = Canvas(self, height=self.bold.metrics("linespace") + 8, width=1, background=OWN, highlightthickness=0)
        self.header.grid(row=0, column=0, sticky=(E, W))
        self.canvas = Canvas(self, width=1, height=1, background=HAND, highlightthickness=0)
        self.canvas.grid(row=1, column=0, sticky=(N, S, E, W))
        scrollbar = Scrollbar(self, orient=VERTICAL, command=self.canvas.yview)
        scrollbar.grid(row=0, column=1, rowspan=2, sticky=(N, S))
        self.canvas.configure(yscrollcommand=scrollbar.set)
        self.canvas.bind("<Double-Button-1>", self.remove_clicked)
        when_resized(self.canvas, lambda width, height: self.draw())

    def show(self, rows):
        """rows: (card, color of the cell on the right or None, its text)"""
        self.rows = rows
        self.draw()

    def draw(self):
        width, height = self.canvas.winfo_width(), self.canvas.winfo_height()
        status = width - self.STATUS_WIDTH
        cost = status - self.COST_WIDTH / 2
        kind = status - self.COST_WIDTH - self.TYPE_WIDTH / 2
        line = self.font.metrics("linespace")
        # A complete deck fits without scrolling if the window is high enough
        self.row_height = min(max(height // DECK_SIZE, line + 2), line + 10)

        self.header.delete("all")
        middle = self.header.winfo_reqheight() / 2
        for x, text, anchor in ((8, "Name", "w"), (kind, "Type", "center"), (cost, "Cost", "center")):
            self.header.create_text(x, middle, text=text, anchor=anchor, fill="white", font=self.bold)

        self.canvas.delete("all")
        for i, (card, color, text) in enumerate(self.rows):
            top, middle, bottom = i * self.row_height, (i + 0.5) * self.row_height, (i + 1) * self.row_height
            self.canvas.create_rectangle(0, top, width, bottom, fill=dict_ID_dark[card.ID], outline=HAND)
            for x, value, anchor in ((8, card.name, "w"), (kind, card.type.capitalize(), "center"), (cost, card.cost, "center")):
                self.canvas.create_text(x, middle, text=value, anchor=anchor, fill="white", font=self.font)
            if color is not None:
                self.canvas.create_rectangle(status, top, width, bottom, fill=color, outline=HAND)
                self.canvas.create_text((status + width) / 2, middle, text=text, fill="#222222", font=self.bold)
        self.canvas.configure(scrollregion=(0, 0, width, max(len(self.rows) * self.row_height, height)),
                              yscrollincrement=self.row_height)

    def remove_clicked(self, event):
        index = int(self.canvas.canvasy(event.y) // self.row_height)
        if 0 <= index < len(self.rows):
            self.on_remove(index)


class DeckSelectionApp:
    def __init__(self):
        self.root, content, screen_width, screen_height = initialize()
        content.destroy()  # only for the board of a game
        self.Gameboard = Gameboard(self.root, None, screen_width, screen_height, None, "Player 1", deck_app=self)
        self.root.title("Deck builder")
        self.selected_cards = []
        self.roles = dict.fromkeys(ROLES)  # role -> identity, None as long as it isn't chosen
        self.name = StringVar(self.root)
        self.saved = self.content()
        self.saved_name = None  # of the deck on the screen, if it is in the decks file
        self.root.minsize(1000, 650)
        self.root.geometry(f"{round(screen_width * 0.9)}x{round(screen_height * 0.85)}")  # when it isn't maximized
        maximize(self.root)
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_columnconfigure(1, weight=0, minsize=max(430, round(screen_width * 0.24)))
        self.root.grid_rowconfigure(0, weight=0)
        self.root.grid_rowconfigure(1, weight=1)
        self.create_toolbar()
        self.create_roles()
        self.create_cards()
        self.create_deck_panel()
        self.root.protocol("WM_DELETE_WINDOW", self.quit)
        self.name.trace_add("write", lambda *_: self.update_save())
        self.update_deck()

    # Widgets

    def create_toolbar(self):
        toolbar = Frame(self.root)
        toolbar.grid(row=0, column=0, sticky=(N, S, E, W), padx=5, pady=5)
        toolbar.grid_rowconfigure(0, weight=1)
        toolbar.grid_columnconfigure(3, weight=1)
        for column, (text, command) in enumerate((("New deck", self.new_deck), ("Load deck", self.choose_deck_to_load),
                                                  ("Delete deck", self.choose_deck_to_delete))):
            Button(toolbar, text=text, command=command).grid(row=0, column=column, padx=(0, 8))
        self.message = Label(toolbar, text="", font=("Arial", 11), width=1, justify=LEFT, anchor="w")
        self.message.grid(row=0, column=3, sticky=(E, W), padx=10)
        when_resized(self.message, lambda width, height: self.message.configure(wraplength=width))

    def create_roles(self):
        """Above the deck: the identity of each role, how many cards it has and how many it needs."""
        frame = Frame(self.root)
        frame.grid(row=0, column=1, sticky=(N, S, E, W), padx=5, pady=5)
        self.role_buttons, self.counts = {}, {}
        for column, role in enumerate((*ROLES, "total")):
            frame.grid_columnconfigure(column, weight=1, uniform="roles")
            box = Frame(frame, background=HAND)
            box.grid(row=0, column=column, sticky=(N, S, E, W), padx=2)
            box.grid_columnconfigure((0, 3), weight=1)
            Label(box, text=role.capitalize(), font=("Arial", 9), background=HAND).grid(row=0, column=0, columnspan=4)
            if role == "total":
                Label(box, text="Deck", font=("Arial", 10, "bold"), background=HAND, pady=4).grid(row=1, column=0, columnspan=4)
            else:
                button = Menubutton(box, font=("Arial", 10, "bold"), foreground="white", activeforeground="white",
                                    relief="flat", borderwidth=0, highlightthickness=0, cursor="hand2", pady=4, padx=2)
                menu = Menu(button, tearoff=False, font=("Arial", 11))
                for identity in dict_identities:
                    menu.add_command(label=identity.capitalize(), background=dict_ID_dark[identity], foreground="white",
                                     activebackground=CLICK, activeforeground="#222222",
                                     command=lambda role=role, identity=identity: self.set_role(role, identity))
                button.configure(menu=menu)
                button.grid(row=1, column=0, columnspan=4, sticky=(E, W))
                self.role_buttons[role] = button
            # Two labels, because only the number of cards in the deck changes color
            count = Label(box, font=("Arial", 14, "bold"), background=HAND, padx=0)
            count.grid(row=2, column=1, sticky=E)
            needed = CARDS_PER_IMPORTANCE.get(role, DECK_SIZE)
            Label(box, text=f"/{needed}", font=("Arial", 14, "bold"), background=HAND, padx=0).grid(row=2, column=2, sticky=W)
            state = Label(box, font=("Arial", 9), background=HAND)
            state.grid(row=3, column=0, columnspan=4)
            self.counts[role] = count, state

    def create_cards(self):
        frame = Frame(self.root)
        frame.grid(row=1, column=0, sticky=(N, S, E, W), padx=5, pady=(0, 5))
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_rowconfigure(0, weight=1)
        self.cards_canvas = Canvas(frame, highlightthickness=0, width=1, height=1)
        self.cards_canvas.grid(row=0, column=0, sticky=(N, S, E, W))
        scrollbar = Scrollbar(frame, orient=VERTICAL, command=self.cards_canvas.yview)
        scrollbar.grid(row=0, column=1, sticky=(N, S))
        self.cards_canvas.configure(yscrollcommand=scrollbar.set)
        inside = Frame(self.cards_canvas)
        inside.grid_columnconfigure(0, weight=1)
        self.inside_window = self.cards_canvas.create_window((0, 0), window=inside, anchor="nw")
        self.identity_rows = {}
        for i, identity in enumerate(dict_identities):
            row = IdentityRow(inside, identity, self.Gameboard)
            row.frame.grid(row=i, column=0, sticky=(N, S, E, W))
            inside.grid_rowconfigure(i, weight=1, uniform="identities")
            self.identity_rows[identity] = row
        when_resized(self.cards_canvas, self.resize_cards)
        for event in ("<MouseWheel>", "<Button-4>", "<Button-5>"):  # the last two are the wheel on Linux
            self.root.bind_all(event, self.scroll)
            self.root.bind_all(event.replace("<", "<Shift-"), lambda e: self.scroll(e, sideways=True))

    def create_deck_panel(self):
        panel = Frame(self.root)
        panel.grid(row=1, column=1, sticky=(N, S, E, W), padx=5, pady=(0, 5))
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(0, weight=1)
        self.deck_list = DeckList(panel, self.remove_card)
        self.deck_list.grid(row=0, column=0, columnspan=2, sticky=(N, S, E, W))
        Label(panel, text="Click a card to add it, double-click a line to remove it", font=("Arial", 9)).grid(row=1, column=0, columnspan=2)
        Label(panel, text="Name of the deck:", font=("Arial", 10)).grid(row=2, column=0, sticky=W)
        Entry(panel, textvariable=self.name, font=("Arial", 12), width=10).grid(row=3, column=0, sticky=(N, S, E, W), padx=(0, 8))
        self.save_button = Button(panel, text="Save deck", font=("Arial", 11, "bold"), command=self.save_deck)
        self.save_button.grid(row=3, column=1)
        # Fixed height, so that the list doesn't move when the text changes
        self.problem_label = Label(panel, font=("Arial", 10), foreground=NOT_ENOUGH, height=3, wraplength=400, justify=LEFT, anchor="nw")
        self.problem_label.grid(row=4, column=0, columnspan=2, sticky=(E, W), pady=(4, 0))

    def resize_cards(self, width, height):
        """Make VISIBLE_ROWS identities fill the height, the cards keeping their normal proportions."""
        board = self.Gameboard
        row_height = max(height // VISIBLE_ROWS, MIN_ROW_HEIGHT)
        board.card_height = next(iter(self.identity_rows.values())).card_height(row_height)
        board.card_width = round(board.card_height * board.normal_card_width / board.normal_card_height)
        board.scale_fonts()
        for row in self.identity_rows.values():
            row.canvas.configure(height=board.card_height, xscrollincrement=board.card_width)
            for card in row.display_cards:
                card.resize()
        total = row_height * len(self.identity_rows)
        self.cards_canvas.itemconfigure(self.inside_window, width=width, height=total)
        self.cards_canvas.configure(scrollregion=(0, 0, width, total), yscrollincrement=row_height // STEPS_PER_ROW)

    def scroll(self, event, sideways=False):
        """Mouse wheel: from an identity to another, or along the cards of one with Shift."""
        path = str(event.widget)
        if isinstance(event.widget, str) or event.widget.winfo_toplevel() != self.root:
            return  # a menu, or the window to pick a deck
        steps = -1 if event.num == 4 or event.delta > 0 else 1
        if path.startswith(str(self.deck_list)):
            self.deck_list.canvas.yview_scroll(3 * steps, "units")
        elif not sideways:
            self.cards_canvas.yview_scroll(steps, "units")
        else:
            for row in self.identity_rows.values():
                if path.startswith(str(row.frame) + "."):
                    row.canvas.xview_scroll(steps, "units")

    # The deck

    def role_of(self, identity):
        return next((role for role, chosen in self.roles.items() if chosen == identity), None)

    def set_role(self, role, identity):
        """The cards stay. If the identity already had a role, the two are swapped."""
        old_role = self.role_of(identity)
        if old_role is not None:
            self.roles[old_role] = self.roles[role]
        self.roles[role] = identity
        self.show_message("")
        self.update_deck()

    def add_card(self, clicked):
        """A card of the left part was clicked. Only its number of copies is limited."""
        limit = MAX_COPIES[clicked.rare]
        if sum((card.ID, card.name) == (clicked.ID, clicked.name) for card in self.selected_cards) >= limit:
            self.show_message(f"{clicked.name}: {limit} {'copy' if limit == 1 else 'copies'} at most")
            return
        self.selected_cards.append(dict_identities[clicked.ID][clicked.name]())
        self.show_message("")
        self.update_deck()

    def remove_card(self, index):
        del self.selected_cards[index]
        self.show_message("")
        self.update_deck()

    def card_list(self):
        return [(card.ID, card.name) for card in self.selected_cards]

    def deck_name(self):
        return self.name.get().strip()

    def content(self):
        """What would be lost without saving."""
        return self.deck_name(), dict(self.roles), sorted(self.card_list())

    def problem(self):
        """Why the deck can't be saved, or None."""
        if None in self.roles.values():
            return "Pick the main, secondary and splash factions, above the deck."
        numbers = Counter(card.ID for card in self.selected_cards)
        problems = [f"{identity.capitalize()}: {difference_text(numbers[identity], needed)}"
                    for identity in dict_identities
                    if numbers[identity] != (needed := CARDS_PER_IMPORTANCE.get(self.role_of(identity), 0))]
        if problems:
            return ", ".join(problems)
        if not self.deck_name():
            return "Type a name for the deck."
        return deck_problem(self.deck_name(), self.card_list())

    # What is displayed

    def update_deck(self):
        self.selected_cards.sort(key=lambda card: (card.cost, card.name))
        numbers = Counter(card.ID for card in self.selected_cards)
        copies = Counter(self.card_list())
        undecided = None in self.roles.values()

        for role, (count_label, state_label) in self.counts.items():
            needed = CARDS_PER_IMPORTANCE.get(role, DECK_SIZE)
            count = len(self.selected_cards) if role == "total" else numbers[self.roles[role]]
            color = difference_color(count, needed)
            count_label.configure(text=count, foreground=color or "white")
            state_label.configure(text=difference_text(count, needed), foreground=color or SUCCESS)
        for role, button in self.role_buttons.items():
            identity = self.roles[role]
            color = dict_ID_dark[identity] if identity else OWN
            button.configure(text=f"{identity.capitalize() if identity else 'Choose'} \u25be", background=color, activebackground=color)

        status = {}  # identity -> color and text of the cell on the right of its cards
        for identity, row in self.identity_rows.items():
            role, count = self.role_of(identity), numbers[identity]
            needed = CARDS_PER_IMPORTANCE.get(role, 0)
            if role is None and undecided:
                status[identity] = NOT_ENOUGH, "?"  # it can still get a role
            else:
                status[identity] = difference_color(count, needed), f"{count - needed:+d}"
            title = identity.capitalize()
            if role is not None:
                title += f" - {role} {count}/{needed}"
            elif count:
                title += f" - no role, {count} in the deck"
            row.title.configure(text=title)

        rows = []
        for card in self.selected_cards:
            limit = MAX_COPIES[card.rare]
            too_many_copies = copies[card.ID, card.name] > limit  # only in a deck changed outside of this window
            rows.append((card, *((TOO_MANY, f"max {limit}") if too_many_copies else status[card.ID])))
        self.deck_list.show(rows)
        self.update_save()

    def update_save(self):
        problem = self.problem()
        self.problem_label.configure(text=problem or "")
        enable_button(self.save_button, problem is None)

    def show_message(self, text, color=ERROR):
        self.message.configure(text=text, foreground=color)

    # Saved decks

    def can_discard(self):
        """Ask before losing changes that were not saved."""
        return not self.selected_cards or self.content() == self.saved or ask(
            self.root, "Unsaved deck", "This deck has changes that are not saved. Lose them?", "Lose them")

    def set_deck(self, name, roles, cards):
        self.selected_cards = [dict_identities[identity][card_name]() for identity, card_name in cards]
        self.roles = dict(zip(ROLES, roles))
        self.name.set(name)
        self.saved = self.content()
        self.show_message("")
        self.update_deck()

    def new_deck(self):
        if self.can_discard():
            self.set_deck("", [None] * len(ROLES), [])
            self.saved_name = None

    def loading_problem(self, name, cards):
        """Why this deck can't be opened here, or None. Decks that break the rules can: to fix them."""
        for identity, card_name in cards:
            if card_name not in dict_identities.get(identity, {}):
                return f"Unknown card: {card_name}"
        return None

    def choose_deck_to_load(self):
        """Load a deck picked in the list of saved decks, like at the start of a game."""
        if not self.can_discard():
            return
        deck = self.Gameboard.ask_for_deck("Load", self.loading_problem)
        if deck is not None:
            # A broken deck can have fewer or more identities than roles
            identities = [*deck_identities(deck["cards"]), *[None] * len(ROLES)][:len(ROLES)]
            self.set_deck(deck["name"], identities, deck["cards"])
            self.saved_name = deck["name"]

    def choose_deck_to_delete(self):
        """Remove a deck picked in the list of saved decks from the decks file, after asking to be sure."""
        deck = self.Gameboard.ask_for_deck("Delete", lambda name, cards: None)  # broken decks can go too
        if deck is None:
            return
        name = deck["name"]
        if not ask(self.root, "Delete deck", f"Delete {name}? This can't be undone.", "Delete"):
            return
        self.write_decks([saved for saved in load_decks() if saved["name"] != name])
        if name == self.saved_name:
            self.saved = self.saved_name = None  # the deck on the screen is the only one left: closing it asks to be sure
        self.show_message(f"{name} deleted", SUCCESS)

    def write_decks(self, decks):
        write_json(DECKS_FILE, decks, indent=4)

    def save_deck(self):
        """Two decks can't have the same name: the saved one is replaced. The deck stays on the screen."""
        if self.problem() is not None:
            return
        name = self.deck_name()
        decks = load_decks()
        others = [saved for saved in decks if saved["name"] != name]
        if len(others) < len(decks) and name != self.saved_name and not ask(
                self.root, "Replace deck", f"Another deck is already named {name}. Replace it?", "Replace"):
            return
        self.write_decks([*others, {"name": name, "cards": self.card_list()}])
        self.saved, self.saved_name = self.content(), name
        self.show_message(f"{name} saved", SUCCESS)

    def quit(self):
        if self.can_discard():
            self.root.destroy()

def main():
    remove_codes()
    DeckSelectionApp().root.mainloop()

if __name__ == "__main__":
    main()
