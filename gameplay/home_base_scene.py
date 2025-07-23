
import tkinter as tk
from ui_elements.camp_scene.people_panel  import PeoplePanel
from ui_elements.camp_scene.console_log   import ConsoleLog
from ui_elements.camp_scene.status_box    import StatusBox
from ui_elements.camp_scene.nav_buttons   import NavButtons


from pathlib import Path, PurePath
from PIL import Image, ImageTk

_GRAPHICS = "ui_elements/camp_scene/graphics"

def _png(name, cache={}):
    if name not in cache:
        cache[name] = ImageTk.PhotoImage(file =f"{_GRAPHICS}/{name}")
    return cache[name]


class HomeBaseScene:
    def __init__(self, root, scorekeeper):
        self.scorekeeper = scorekeeper
        
        if scorekeeper is None:
            raise ValueError("scorekeeper cannot be None in HomeBaseScene, Check UI initialization!!!")
        
        self.root    = root
        self.widgets = []
        
        bg = tk.Label(root, image=_png("mainmenu.png"))
        bg.place(x=0, y=0, relwidth=1, relheight=1)
        self.widgets.append(bg)
        
        self.people = PeoplePanel(root, scorekeeper)      ; self.widgets += self.people.widgets
        for h in self.scorekeeper.camp_survivors:
            self.people.add_humanoid(h)
        
        self.console  = ConsoleLog(root)       ; self.widgets += self.console.widgets
        self.status   = StatusBox(root)        ; self.widgets += self.status.widgets
        self.nav      = NavButtons(root, callback=lambda i: print("nav", i), scorekeeper=scorekeeper) ; self.widgets += self.nav.widgets
    
    def add_survivor(self, h):
        self.people.add_humanoid(h)
        
    def destroy(self):
        for w in self.widgets:
            w.destroy()
        self.widgets.clear()
