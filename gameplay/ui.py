from logging import root
import math
import tkinter as tk

from gameplay.ambulance_scene import AmbulanceScene
from gameplay.forager_scene import ForagerScene
from gameplay.home_base_scene import HomeBaseScene
from gameplay.enums import Scene

from ui_elements.clock import Clock
from ui_elements.camp_scene.day_counter   import DayCounter
from ui_elements.camp_scene.console_log   import ConsoleLog


def on_click(event): # This function is bound to mouse click events on the root window.
    # event.x, event.y  coords relative to the widget
    # event.x_root, event.y_root  coords relative to the screen
    print(f"Click at  widget=({event.x}, {event.y})   screen=({event.x_root}, {event.y_root})")
    
    
class UI(object):
    def __init__(self, data_parser=None, scorekeeper=None, data_fp=None, suggest=None, log=None):
        # Base window setup
        w, h = 1280, 850
        self.root = tk.Tk()
        self.root.title("Beaverworks SGAI 2023 - Dead or Alive")
        self.root.geometry(f"{w}x{h}")
        self.root.resizable(False, False)

        # Top bar with all persistent elements
        top_bar = tk.Frame(self.root, height=80, background= "#2C2C2C")
        top_bar.pack(side=tk.TOP, fill=tk.X)
        top_bar.pack_propagate(False)
        
        self.topbar_bg = tk.PhotoImage(file="gameplay/bgtop.png")
        bg_label = tk.Label(top_bar, image=self.topbar_bg)
        bg_label.place(x=-10, y=0, relwidth=1, relheight=1)
        
        # Place widgets directly on the background using absolute positioning
        # Day counter
        self.day_counter = DayCounter(bg_label, x=10, y=15, w=120, h=30)
        
        # Navigation buttons placed directly on background
        btn_home = tk.Button(bg_label, text="Home Base", command=lambda: self.show_scene(Scene.HOME_BASE),
                           relief="flat", bd=0, highlightthickness=0)
        btn_home.place(x=140, y=30, width=70, height=20)
        
        btn_ambulance = tk.Button(bg_label, text="Ambulance", command=lambda: self.show_scene(Scene.AMBULANCE),
                                relief="flat", bd=0, highlightthickness=0)
        btn_ambulance.place(x=232, y=30, width=69, height=23)
        
        btn_forager = tk.Button(bg_label, text="Forager", command=lambda: self.show_scene(Scene.FORAGER),
                              relief="flat", bd=0, highlightthickness=0)
        btn_forager.place(x=323, y=27, width=50, height=22)
        
        # Console log placed directly on background
        self.console = ConsoleLog(bg_label, x=420, y=5, w=400, h=70)
        
        # Clock placed directly on background
        self.clock = Clock(bg_label, 200, 70, None, scorekeeper)

        self.data_parser = data_parser
        self.data_fp = data_fp
        self.scorekeeper = scorekeeper
        self.log = log
        self.suggest = suggest
        
        # Scenes now live in their own content frame, so top nav buttons can be persistent over scenes
        self.content_frame = tk.Frame(self.root)
        self.content_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        
        # change active_scene + active_scene_name into
        # home_base constructor + Scene.HOME_BASE 
        # when finished building the home_base scene
        self.active_scene      = AmbulanceScene(self.content_frame, self.data_fp, self.data_parser, self.scorekeeper, self.log, self.suggest)
        self.active_scene_name = Scene.AMBULANCE
        self.show_scene(self.active_scene_name)
        
        
        # DEBUGGING
        # Coordinate logging 
        self.root.bind("<Button-1>", on_click)
        
        
        ####
        self.root.mainloop()

    def show_scene(self, scene: Scene):
        if scene == self.active_scene_name:
            return
        for child in self.content_frame.winfo_children():
            child.destroy()
        
        if scene is Scene.AMBULANCE:
            self.active_scene = AmbulanceScene(self.content_frame, self.data_fp, self.data_parser, self.scorekeeper, self.log, self.suggest)
        elif scene is Scene.FORAGER:
            self.active_scene = ForagerScene(self.content_frame)
        elif scene is Scene.HOME_BASE:
            self.active_scene = HomeBaseScene(self.content_frame, self.scorekeeper, nav_callback=self.show_scene, console=self.console, day_counter=self.day_counter)
        else:
            raise ValueError(f"Unknown scene: {scene}")

        self.active_scene_name = scene
