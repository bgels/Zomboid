import tkinter as tk
from pathlib import Path
from PIL import Image, ImageTk

_GRAPHICS = Path(__file__).parent / "graphics"

def _png(name, cache={}):
    if name not in cache:
        cache[name] = ImageTk.PhotoImage(file=_GRAPHICS/name)
    return cache[name]

class NavButtons:
    """
    Three 75×75 image‑buttons at (807,400/519/638) plus grey bars behind.
    """
    def __init__(self, parent, callback):
        self.widgets = []
        # grey bars
        for top in (407, 526, 645):
            bar = tk.Frame(parent, bg="#929292", width=304, height=62)
            bar.place(x=933, y=top)
            self.widgets.append(bar)

        def add(idx, png, y_off):
            pic = _png(png)
            btn = tk.Button(parent, image=pic, bd=0, relief="flat",
                            command=lambda i=idx: callback(i))
            btn.image = pic
            btn.place(x=807, y=y_off, width=75, height=75)
            self.widgets.append(btn)

        add(0, "button_1.png", 638)
        add(1, "button_2.png", 519)
        add(2, "button_3.png", 400)

    def destroy(self): [w.destroy() for w in self.widgets]
