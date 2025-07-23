import tkinter as tk
from pathlib import Path
from PIL import Image, ImageTk
from gameplay.humanoid import Humanoid
import random

# pls dont change the path, it will explode
_GRAPHICS = Path(__file__).parent / "graphics"


# WORK IN PROGRESS
def _png(name, cache={}):
    if name not in cache:
        cache[name] = ImageTk.PhotoImage(file=_GRAPHICS/name)
    return cache[name]

class NavButtons:
    """
    Three 75×75 image‑buttons at (807,400/519/638) plus grey bars behind.
    """
    def __init__(self, parent, callback, scorekeeper=None):
        self.widgets = []
        self.scorekeeper = scorekeeper
    
        
        # grey bars
        for top in (407, 526, 645):
            bar = tk.Frame(parent, bg="#929292", width=304, height=62)
            bar.place(x=933, y=top)
            self.widgets.append(bar)

        def add(idx, png, y_off):
            pic = _png(png)
            btn = tk.Button(parent, image=pic, bd=0, relief="flat",
                            command=lambda i=idx: self._click(i, callback))
            btn.image = pic
            btn.place(x=800, y=y_off, width=75, height=75)
            self.widgets.append(btn)

        add(0, "button_1.png", 638)
        add(1, "button_2.png", 519)
        add(2, "button_3.png", 400)
    
    
    # fully AI written btw, review below
    def _click(self, idx, external_cb):
        # let the main UI react first
        external_cb(idx)

        # demo: if idx==2 spawn a random survivor
        if idx == 2 and self.scorekeeper:
            h = Humanoid(fp=f"test_{random.randint(0,9999)}.png",
                         state="healthy")
            self.scorekeeper.save(h)
            # if HomeBase is currently active, update its panel:
            if hasattr(external_cb, "__self__") and \
               hasattr(external_cb.__self__, "active_scene") and \
               hasattr(external_cb.__self__.active_scene, "add_survivor"):
                external_cb.__self__.active_scene.add_survivor(h)

    def destroy(self): [w.destroy() for w in self.widgets]
