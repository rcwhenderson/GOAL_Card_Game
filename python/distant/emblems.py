"""Symbols of the identities, shown on the cards."""
from math import cos, sin, pi
from tkinter import Canvas

class Emblem(Canvas):
    """Symbol of an identity, drawn with shapes so that it follows the size of the card."""
    def __init__(self, parent, identity, color, background, height=1):
        super().__init__(parent, width=1, height=height, background=background, highlightthickness=0)
        self.identity, self.color = identity, color
        self.bind("<Configure>", self.draw)

    def draw(self, event):
        self.delete("all")
        r = min(event.width, event.height) * 0.46
        x, y = event.width / 2, event.height / 2
        c, bg = self.color, self["background"]
        def oval(a, b, rx, ry=None, **k):
            ry = ry or rx
            self.create_oval(x+(a-rx)*r, y+(b-ry)*r, x+(a+rx)*r, y+(b+ry)*r, **{"fill": c, "outline": "", **k})
        def poly(*p, **k):
            self.create_polygon([q for a, b in p for q in (x+a*r, y+b*r)], **{"fill": c, **k})
        if self.identity == "WILDLIFE":  # paw
            oval(0, .4, .5, .42)
            for a, b in ((-.72, -.1), (-.28, -.55), (.28, -.55), (.72, -.1)): oval(a, b, .2, .27)
        elif self.identity == "HISTORICAL":  # waving flag
            top = [(-.6 + 1.5*t/20, -.78 + .13*sin(t/20*2*pi)) for t in range(21)]
            poly(*top, *[(a, b + .95) for a, b in reversed(top)])
            poly((-.74,-.9),(-.6,-.9),(-.6,.98),(-.74,.98))
            oval(-.67, -.92, .12)
        elif self.identity == "FANTASY":  # open book
            for side in (-1, 1):
                edge = [(side*(.06 + .9*t/12), -.5 - .2*sin(t/12*pi)) for t in range(13)]
                poly(*edge, *[(a, b + 1.08) for a, b in reversed(edge)])
                for n in range(3):
                    line = [(side*(.22 + .58*t/12), -.32 + n*.28 - .13*sin((t/12*.65 + .18)*pi)) for t in range(13)]
                    self.create_line([q for a, b in line for q in (x+a*r, y+b*r)], fill=bg, width=max(r*.07, 1))
            poly((-.96,.66),(-.06,.66),(0,.72),(.06,.66),(.96,.66),(.96,.78),(.1,.78),(0,.88),(-.1,.78),(-.96,.78))
        elif self.identity == "FUTURISTIC":  # atom
            for t in (0, pi/3, 2*pi/3):
                pts = [(cos(u)*cos(t)-.36*sin(u)*sin(t), cos(u)*sin(t)+.36*sin(u)*cos(t)) for u in (i*pi/24 for i in range(48))]
                poly(*pts, fill="", outline=c, width=max(r*.07, 1))
            oval(0, 0, .18)
        else:  # MONSTROUS: skull
            oval(0, -.2, .75, .7); poly((-.42,.3),(.42,.3),(.42,.9),(-.42,.9))
            for a in (-.32, .32): oval(a, -.12, .2, .22, fill=bg)
            poly((0,.12),(-.1,.34),(.1,.34), fill=bg)
            for a in (-.15, .15): poly((a-.03,.6),(a+.03,.6),(a+.03,.92),(a-.03,.92), fill=bg)
