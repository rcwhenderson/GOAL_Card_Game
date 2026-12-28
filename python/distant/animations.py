"""Small Tk animations (glows, flashes, floating text). They only run on the clients."""
from tkinter import Label
from tools import scaled_font

FRAME_MS = 40

GLOW_COLOR = {"loss": "#D70040", "gain": "#50C878", "mixed": "#FFB000", "gear": "#89CFF0", "draw": "#7DF9FF", "turn": "#FF8C00"}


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
    def __init__(self, widget, duration_ms, apply, on_end=None):
        self.widget = widget
        self.n_frames = max(duration_ms // FRAME_MS, 1)
        self.apply = apply
        self.on_end = on_end
        self.frame = 0
        self.cancelled = False
        self.run()

    def run(self):
        if self.cancelled or not self.widget.winfo_exists():
            return
        self.apply(self.frame / self.n_frames)
        if self.frame < self.n_frames:
            self.frame += 1
            self.widget.after(FRAME_MS, self.run)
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


def float_text(parent, text, color, slot=0, on_click=None, on_end=None, duration_ms=1400):
    """Text rising over a widget, then disappearing. slot: 1, 2... to start lower than other texts."""
    label = Label(parent, text=text, background=color, foreground="white" if color == GLOW_COLOR["loss"] else "black", font=scaled_font(16, "bold"), borderwidth=2, relief="raised", padx=4)
    if on_click != None:
        label.bind("<Button-1>", lambda e: on_click())

    def apply(progress):
        # Rises during the first half, then stays still to be read
        label.place(relx=0.5, rely=0.55 + 0.17 * slot - 0.2 * min(2 * progress, 1), anchor="center")

    def end():
        label.destroy()
        if on_end != None:
            on_end()
    label.lift()
    Animation(label, duration_ms, apply, end)
    return label
