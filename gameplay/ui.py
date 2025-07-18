import math
import tkinter as tk
from ui_elements.clock import Clock
from gameplay.ambulance_scene import AmbulanceScene
from gameplay.forager_scene import ForagerScene
from gameplay.home_base_scene import HomeBaseScene

class UI(object):
    def __init__(self, data_parser=None, scorekeeper=None, data_fp=None, suggest=None, log=None):
        # Base window setup
        w, h = 1280, 800
        self.root = tk.Tk()
        self.root.title("Beaverworks SGAI 2023 - Dead or Alive")
        self.root.geometry(f"{w}x{h}")
        self.root.resizable(False, False)

        # Persistent clock
        self.clock = Clock(self.root, w, h, 12, 0)

        # Scene switch buttons
        button_frame = tk.Frame(self.root)
        button_frame.pack(side=tk.TOP, pady=10)
        tk.Button(button_frame, text="Ambulance", command=lambda: self.show_scene('ambulance')).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Forager", command=lambda: self.show_scene('forager')).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Home Base", command=lambda: self.show_scene('home_base')).pack(side=tk.LEFT, padx=5)

        self.data_parser = data_parser
        self.data_fp = data_fp
        self.scorekeeper = scorekeeper
        self.log = log
        self.suggest = suggest
        self.current_scene = None
        self.show_scene('ambulance')
        self.root.mainloop()

    def show_scene(self, scene_name):
        if self.current_scene:
            self.current_scene.destroy()  # Remove current scene's widgets
        if scene_name == 'ambulance':
            self.current_scene = AmbulanceScene(self.root, self.data_fp, self.data_parser, self.scorekeeper, self.log, self.suggest)
        elif scene_name == 'forager':
            self.current_scene = ForagerScene(self.root)
        elif scene_name == 'home_base':
            self.current_scene = HomeBaseScene(self.root)