import math
import tkinter as tk
from ui_elements.clock import Clock
from gameplay.ambulance_scene import AmbulanceScene
from gameplay.forager_scene import ForagerScene
from gameplay.home_base_scene import HomeBaseScene
from gameplay.supply_runner_scene import SupplyRunnerScene
from gameplay.enums import Scene

class UI(object):
    def __init__(self, data_parser=None, scorekeeper=None, data_fp=None, suggest=None, log=None):
        # Base window setup
        w, h = 1280, 800
        self.root = tk.Tk()
        self.root.title("Beaverworks SGAI 2023 - Dead or Alive")
        self.root.geometry(f"{w}x{h}")
        self.root.resizable(False, False)


        

        # Scene switch buttons
        button_frame = tk.Frame(self.root)
        button_frame.pack(side=tk.TOP, pady=10)
        tk.Button(button_frame, text="Ambulance", command=lambda: self.show_scene(Scene.AMBULANCE)).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Forager", command=lambda: self.show_scene(Scene.FORAGER)).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text = "Supply Runner", command=lambda: self.show_scene(Scene.SUPPLY_RUNNER)).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Home Base", command=lambda: self.show_scene(Scene.HOME_BASE)).pack(side=tk.LEFT, padx=5)
        

        self.data_parser = data_parser
        self.data_fp = data_fp
        self.scorekeeper = scorekeeper
        self.log = log
        self.suggest = suggest

        # Persistent clock
        self.clock = Clock(self.root, w, h, Scene.HOME_BASE, self.scorekeeper)

        # change active_scene + active_scene_name into
        # home_base constructor + Scene.HOME_BASE 
        # when finished building the home_base scene
        self.active_scene      = HomeBaseScene(self.root, self.clock)
        self.active_scene_name = Scene.HOME_BASE
        self.clock.update_scene(self.active_scene)
        self.show_scene(self.active_scene_name)
        self.root.mainloop()

    def show_scene(self, scene: Scene):
        if scene == self.active_scene_name:
            return
        if self.active_scene is not None:
            self.active_scene.destroy()
        if scene is Scene.AMBULANCE:
            self.active_scene = AmbulanceScene(self.root, self.data_fp, self.data_parser, self.scorekeeper, self.clock, self.log, self.suggest)
        elif scene is Scene.FORAGER:
            self.active_scene = ForagerScene(self.root, self.clock)
        elif scene is Scene.HOME_BASE:
            self.active_scene = HomeBaseScene(self.root, self.clock)
        elif scene is Scene.SUPPLY_RUNNER:
            self.active_scene = SupplyRunnerScene(self.root, self.clock)
        self.active_scene_name = scene
        self.clock.update_scene(self.active_scene)