import math
import tkinter as tk
from ui_elements.clock import Clock
from gameplay.ambulance_scene import AmbulanceScene
from gameplay.forager_scene import ForagerScene
from gameplay.home_base_scene import HomeBaseScene
from gameplay.enums import Scene
from enum import Enum
from gameplay.summary_scene import SummaryScene
from gameplay.scorekeeper import ScoreKeeper
from endpoints.data_parser import DataParser

class UI(object):
    def __init__(self, data_parser=None, scorekeeper=None, data_fp=None, suggest=None, log=None):
        print("UI: __init__ started.") # <--- ADD THIS
        # Base window setup
        w, h = 1280, 800
        self.root = tk.Tk()
        self.root.title("Beaverworks SGAI 2023 - Dead or Alive")
        self.root.geometry(f"{w}x{h}")
        self.root.resizable(False, False)
        print("UI: Tkinter root window created.") # <--- ADD THIS

        # Persistent clock
        self.clock = Clock(self.root, w, h, 12, 0) # Ensure Clock's init doesn't have issues
        print("UI: Clock initialized.") # <--- ADD THIS

        # Scene switch buttons
        button_frame = tk.Frame(self.root)
        button_frame.pack(side=tk.TOP, pady=10)
        tk.Button(button_frame, text="Ambulance", command=lambda: self.show_scene(Scene.AMBULANCE)).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Forager", command=lambda: self.show_scene(Scene.FORAGER)).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Home Base", command=lambda: self.show_scene(Scene.HOME_BASE)).pack(side=tk.LEFT, padx=5)

        self.data_parser = data_parser
        self.data_fp = data_fp
        self.scorekeeper = scorekeeper
        self.log = log
        self.suggest = suggest

        self.root.bind("<<StartNewDay>>", self._handle_start_new_day)

        self.game_hour = 12
        self.game_minute = 0
        self.day_end_hour = 18
        self.game_time_update_interval_ms = 1000
        self.game_minute_increment_per_interval = 10
        self.game_timer_id = None

        # Initialize the first scene.
        # IMPORTANT: Ensure data_fp, data_parser, scorekeeper, log, suggest are not None
        # when AmbulanceScene is initialized, otherwise it might crash internally.
        # If these are None, you might need to instantiate them before passing.
        # For example:
        # if self.data_parser is None:
        #     self.data_parser = DataParser(data_fp="path/to/your/data") # You'll need a real path here
        # if self.scorekeeper is None:
        #     self.scorekeeper = ScoreKeeper(shift_len=600, capacity=10) # Example values
        
        # Current initialization of AmbulanceScene
        self.active_scene      = AmbulanceScene(self.root, self.data_fp, self.data_parser, self.scorekeeper, self.log, self.suggest)
        self.active_scene_name = Scene.AMBULANCE
        print(f"UI: Initial scene set to {self.active_scene_name.value}.") # <--- ADD THIS
        self.show_scene(self.active_scene_name)
        print("UI: show_scene called for initial scene.") # <--- ADD THIS

        self._start_game_time_loop()
        print("UI: Game time loop started.") # <--- ADD THIS

        print("UI: Calling root.mainloop()...") # <--- ADD THIS
        self.root.mainloop()
        print("UI: root.mainloop() exited.") # <--- ADD THIS (This will only print after the window is closed)

    def _start_game_time_loop(self):
        print("Game Time Loop: Starting...") # <--- ADD THIS
        if self.game_timer_id:
            self.root.after_cancel(self.game_timer_id)
        self.game_timer_id = self.root.after(self.game_time_update_interval_ms, self._update_game_time)
        print(f"Game Time Loop: Day ends at {self.day_end_hour}:00.")

    def _update_game_time(self):
        # ... (rest of the method, already has print for game time) ...
        pass

    def _stop_game_time_loop(self):
        print("Game Time Loop: Stopping...") # <--- ADD THIS
        if self.game_timer_id:
            self.root.after_cancel(self.game_timer_id)
            self.game_timer_id = None
            print("Game Time Loop: Stopped.")

    def show_scene(self, scene: Scene):
        print(f"UI: Attempting to show scene: {scene.value}") # <--- ADD THIS
        if scene == self.active_scene_name:
            print(f"UI: Scene {scene.value} is already active.") # <--- ADD THIS
            return
        if self.active_scene is not None:
            print(f"UI: Destroying previous scene: {self.active_scene_name.value}") # <--- ADD THIS
            self.active_scene.destroy()

        if scene is Scene.AMBULANCE:
            self.active_scene = AmbulanceScene(self.root, self.data_fp, self.data_parser, self.scorekeeper, self.log, self.suggest)
        elif scene is Scene.FORAGER:
            self.active_scene = ForagerScene(self.root)
        elif scene is Scene.HOME_BASE:
            self.active_scene = HomeBaseScene(self.root)
            self._start_game_time_loop()
        elif scene is Scene.SUMMARY:
            self.active_scene = SummaryScene(self.root, self.scorekeeper, self.data_parser)
            self._stop_game_time_loop()
        else:
            print(f"UI: Unknown scene type: {scene}")
            return

        self.active_scene_name = scene
        print(f"UI: Successfully switched to scene: {self.active_scene_name.value}") # <--- ADD THIS

    def _handle_start_new_day(self, event=None):
        print("UI: Handling Start New Day event.") # <--- ADD THIS
        # ... (rest of the method) ...
        pass