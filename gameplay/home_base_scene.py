
import tkinter as tk
from ui_elements.camp_scene.people_panel  import PeoplePanel
from ui_elements.camp_scene.status_box    import StatusBox
from ui_elements.camp_scene.nav_buttons   import NavButtons


from pathlib import Path, PurePath
from PIL import Image, ImageTk

_GRAPHICS = "ui_elements/camp_scene/graphics"

def _png(name, cache={}):
    if name not in cache:
        cache[name] = ImageTk.PhotoImage(file =f"{_GRAPHICS}/{name}")
    return cache[name]

# Console is now in the top bar instead of here

class HomeBaseScene:
    def __init__(self, root, scorekeeper, nav_callback, console=None, day_counter=None):    
        self.scorekeeper = scorekeeper
        self.console = console  # External console from UI
        self.day_counter = day_counter  # External day counter from UI
        
        if scorekeeper is None:
            raise ValueError("scorekeeper cannot be None in HomeBaseScene, Check UI initialization!!!")
        
        self.root    = root
        self.widgets = []
        
        bg = tk.Label(root, image=_png("mainmenu.png"))
        bg.place(x=0, y=0, relwidth=1, relheight=1)
        self.widgets.append(bg)
        
        self.people = PeoplePanel(root, scorekeeper, console=self.console)      ; self.widgets += self.people.widgets
        
        self.status   = StatusBox(root, scorekeeper)        ; self.widgets += self.status.widgets
        self.nav      = NavButtons(root, callback=nav_callback, scorekeeper=scorekeeper, console=self.console, day_counter=self.day_counter) ; self.widgets += self.nav.widgets

        self.refresh_people_panel() # Initial population of the panel

    def add_survivor(self, h):
        self.people.add_humanoid(h) #why not just reference scorekeeper? <------
        
    def refresh_people_panel(self):
        """Refresh the people panel to show current camp population"""
        print("[HOME BASE] Refreshing people panel")
        self.people.refresh_from_scorekeeper()
        self.status.update_stats()  # Also update status to show current population count
        
        # show current assignments
        if hasattr(self.nav, 'refresh_all_assignments'):
            self.nav.refresh_all_assignments()
        
    def destroy(self):
        for w in self.widgets:
            w.destroy()
        self.widgets.clear()
