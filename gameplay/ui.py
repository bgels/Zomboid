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
        top_bar = tk.Frame(self.root, height=80, bg="#F0F0F0")
        top_bar.pack(side=tk.TOP, fill=tk.X, padx=10, pady=5)
        top_bar.pack_propagate(False)
        
        # Left side: Day counter and scene buttons
        left_frame = tk.Frame(top_bar, bg="#F0F0F0")
        left_frame.pack(side=tk.LEFT, fill=tk.Y)
        
        self.day_counter = DayCounter(left_frame)
        for w in self.day_counter.widgets:
            w.pack(side=tk.LEFT, padx=5)
        
        tk.Button(left_frame, text="Home Base", command=lambda: self.show_scene(Scene.HOME_BASE)).pack(side=tk.LEFT, padx=5)
        tk.Button(left_frame, text="Ambulance", command=lambda: self.show_scene(Scene.AMBULANCE)).pack(side=tk.LEFT, padx=5)
        tk.Button(left_frame, text="Forager", command=lambda: self.show_scene(Scene.FORAGER)).pack(side=tk.LEFT, padx=5)
        
        # Center: Console log (compact version)
        center_frame = tk.Frame(top_bar, bg="#F0F0F0")
        center_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=20)
        
        self.console = ConsoleLog(center_frame, x=0, y=0, w=400, h=70)
        
        # Right side: Clock
        right_frame = tk.Frame(top_bar, bg="#F0F0F0")
        right_frame.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Create a small canvas for the clock within the frame
        clock_canvas = tk.Canvas(right_frame, width=100, height=70, bg="#F0F0F0", highlightthickness=0)
        clock_canvas.pack()
        
        self.clock = Clock(clock_canvas, 100, 70, 12, 0)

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
