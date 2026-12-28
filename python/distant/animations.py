"""Small Tk animations (glows, flashes, floating text). They only run on the clients."""
from time import monotonic
from tkinter import Frame, Label
from emblems import Emblem
from tools import DECK, LINE, dict_ID_color, dict_ID_dark, dict_rare_color, scaled_font

FRAME_MS = 40
FLIGHT_FRAME_MS = 33  # movements need more images than colors, but more than 30 per second is a lot of work for the display

GLOW_COLOR = {"loss": "#D70040", "gain": "#50C878", "mixed": "#FFB000", "gear": "#89CFF0", "draw": "#7DF9FF", "turn": "#FF8C00", "effect": "#FF5CD6"}


def mix_colors(widget, color1, color2, factor):
    """Color between color1 (factor 0) and color2 (factor 1). The widget is only needed to read color names."""
    rgb1, rgb2 = widget.winfo_rgb(color1), widget.winfo_rgb(color2)  # 16 bits per channel
    return "#" + "".join(f"{round((a + (b - a) * factor) / 257):02x}" for a, b in zip(rgb1, rgb2))


def round_trip(progress):
    """0 -> 1 -> 0 while progress goes from 0 to 1."""
    return 1 - abs(2 * progress - 1)


class Animation:
    """Calls apply(progress) regularly, with progress going from 0 to 1, until done, cancelled,
    or the widget is destroyed (cards often disappear while they are animated)."""
    def __init__(self, widget, duration_ms, apply, on_end=None, frame_ms=FRAME_MS):
        self.widget = widget
        # Timers of a destroyed widget can call another animation, so they belong to the main window
        self.root = widget.nametowidget(".")
        self.duration = duration_ms / 1000
        self.frame_ms = frame_ms
        self.apply = apply
        self.on_end = on_end
        self.start = monotonic()  # a slow computer shows fewer images, but takes the same time
        self.cancelled = False
        self.run()

    def run(self):
        if self.cancelled or not self.widget.winfo_exists():
            return
        progress = min((monotonic() - self.start) / self.duration, 1)
        self.apply(progress)
        if progress < 1:
            self.root.after(self.frame_ms, self.run)
        elif self.on_end != None:
            self.on_end()

    def cancel(self):
        self.cancelled = True


class Glow:
    """Makes the background of some widgets glow. A new glow replaces the one still running,
    so that two of them never fight over the color."""
    def __init__(self, widgets, base_color):
        self.widgets = widgets
        self.base_color = base_color
        self.animation = None

    def set_color(self, color):
        for widget in self.widgets:
            widget.configure(background=color)

    def show(self, color, factor):
        """Factor 0: normal colors, 1: only the color of the glow."""
        self.set_color(mix_colors(self.widgets[0], self.base_color, color, factor))

    def start(self, color, duration_ms=1000, times=1, stay=False):
        """stay: fade to the color and keep it, instead of coming back to the base color."""
        def apply(progress):
            factor = progress if stay else round_trip(progress * times % 1)
            self.show(color, factor)
        self.stop()
        self.animation = Animation(self.widgets[0], duration_ms, apply)

    def stop(self):
        if self.animation != None:
            self.animation.cancel()
            self.animation = None
            self.show(self.base_color, 0)


def float_text(parent, text, color, slot=0, on_click=None, on_end=None, duration_ms=1400, relx=0.5, rely=0.55, size=16):
    """Text rising over a widget, then disappearing. slot: 1, 2... to start lower than other texts.
    relx, rely: where it starts, as parts of the size of the widget."""
    label = Label(parent, text=text, background=color, foreground="white" if color == GLOW_COLOR["loss"] else "black", font=scaled_font(size, "bold"), borderwidth=2, relief="raised", padx=4)
    if on_click != None:
        label.bind("<Button-1>", lambda e: on_click())

    def apply(progress):
        # Rises during the first half, then stays still to be read
        label.place(relx=relx, rely=rely + 0.17 * slot - 0.2 * min(2 * progress, 1), anchor="center")

    def end():
        label.destroy()
        if on_end != None:
            on_end()
    label.lift()
    Animation(label, duration_ms, apply, end)
    return label


def fly_card(root, card, start, end, border, duration_ms, on_end, back=False):
    """A simplified card sliding over the board. start and end: (center x, center y, width, height)
    in the window. card: its name, ID and rarity, or None to show its back.
    back: it returns to the start in the second half of the animation."""
    flyer = Frame(root, background=DECK if card is None else dict_ID_color[card["ID"]],
                  highlightthickness=4, highlightbackground=border, highlightcolor=border)
    flyer.pack_propagate(False)  # the size only comes from place
    if card is None:
        Label(flyer, text="GOAL", background=DECK, foreground=LINE, font=scaled_font(14, "bold")).pack(expand=True)
    else:
        Label(flyer, text=card["name"], background=dict_ID_dark[card["ID"]], foreground=dict_rare_color[card["rare"]],
              font=scaled_font(9, "bold"), anchor="w", pady=5).pack(fill="x")
        Emblem(flyer, card["ID"], dict_ID_dark[card["ID"]], dict_ID_color[card["ID"]]).pack(fill="both", expand=True, pady=3)

    def apply(progress):
        if back:
            progress = round_trip(progress)
        eased = progress * progress * (3 - 2 * progress)  # starts and stops gently
        x, y, width, height = (round(a + (b - a) * eased) for a, b in zip(start, end))
        flyer.place(x=x, y=y, width=width, height=height, anchor="center")

    def finish():
        flyer.destroy()
        on_end()
    Animation(flyer, duration_ms, apply, finish, FLIGHT_FRAME_MS)


def slide_banner(root, text, color, y, height, duration_ms):
    """A strip crossing the window from left to right, stopping in the middle to be read. A click removes it.
    y: its center, in the window."""
    strip = Frame(root, background=color, highlightthickness=4, highlightbackground=LINE, highlightcolor=LINE, cursor="hand2")
    strip.pack_propagate(False)  # the size only comes from place
    label = Label(strip, text=text, background=color, foreground="#222222", font=scaled_font(34, "bold"))
    label.pack(expand=True)
    for widget in (strip, label):
        widget.bind("<Button-1>", lambda event: strip.destroy())

    def apply(progress):
        # Slows down to the middle during the first 30 %, stays there until 75 %, then speeds up
        if progress < 0.3:
            offset = -(1 - progress / 0.3) ** 2
        else:
            offset = (max(progress - 0.75, 0) / 0.25) ** 2
        strip.place(relx=offset, y=y, relwidth=1, height=height, anchor="w")
    Animation(strip, duration_ms, apply, strip.destroy, FLIGHT_FRAME_MS)
    return strip
