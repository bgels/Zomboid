from logging import root
import math
import tkinter as tk

from gameplay.ambulance_scene import AmbulanceScene
from gameplay.forager_scene import ForagerScene
from gameplay.home_base_scene import HomeBaseScene
from gameplay.enums import Scene

from ui_elements.clock import Clock
from ui_elements.camp_scene.day_counter   import DayCounter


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

        # Persistent clock
        self.clock = Clock(self.root, w, h, 12, 0)


        # Scene switch buttons + frame
        button_frame = tk.Frame(self.root, height=50)
        button_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=10)
        button_frame.pack_propagate(False)
        
        self.day_counter = DayCounter(button_frame)
        for w in self.day_counter.widgets:
            w.pack(side=tk.LEFT, padx=5)
        
        button_frame.pack(side=tk.TOP, pady=10)
        tk.Button(button_frame, text="Home Base", command=lambda: self.show_scene(Scene.HOME_BASE)).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Ambulance", command=lambda: self.show_scene(Scene.AMBULANCE)).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Forager", command=lambda: self.show_scene(Scene.FORAGER)).pack(side=tk.LEFT, padx=5)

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
            self.active_scene = HomeBaseScene(self.content_frame, self.scorekeeper)
        else:
            raise ValueError(f"Unknown scene: {scene}")

        self.active_scene_name = scene
