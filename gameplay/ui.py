import math
import tkinter as tk

from ui_elements.clock import Clock
from gameplay.ambulance_scene import AmbulanceScene
from gameplay.forager_scene import ForagerScene
from gameplay.home_base_scene import HomeBaseScene
from gameplay.supply_runner_scene import SupplyRunnerScene

# PENDING REVIEW
from gameplay.summary_scene import SummaryScene
from gameplay.historical_stats_scene import HistoricalStatsScene

from gameplay.enums import Scene
from enum import Enum

from gameplay.scorekeeper import ScoreKeeper
from endpoints.data_parser import DataParser


# to do
# clock should be on top nav bar
# time management should be in scorekeeper

class UI(object):
    def __init__(self, data_parser=None, scorekeeper=None, data_fp=None, suggest=None, log=None):
        print("UI: __init__ started.")
        w, h = 1280, 800
        self.root = tk.Tk()
        self.root.title("Beaverworks SGAI 2025 - Project Zomboid")
        self.root.geometry(f"{w}x{h}")
        self.root.resizable(False, False)

        self.data_parser = data_parser
        self.data_fp = data_fp
        self.scorekeeper = scorekeeper
        self.log = log
        self.suggest = suggest
        # ----------------------------------------------------

        # Persistent clock - now self.scorekeeper is available
        self.clock = Clock(self.root, w, h, Scene.HOME_BASE, self.scorekeeper, self)
        
        # Set UI reference in scorekeeper for end-of-day transitions
        if self.scorekeeper:
            self.scorekeeper.set_ui(self)
        
        button_frame = tk.Frame(self.root)
        button_frame.pack(side=tk.TOP, pady=10)
        tk.Button(button_frame, text="Ambulance", command=lambda: self.show_scene(Scene.AMBULANCE)).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Forager", command=lambda: self.show_scene(Scene.FORAGER)).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text = "Supply Runner", command=lambda: self.show_scene(Scene.SUPPLY_RUNNER)).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Home Base", command=lambda: self.show_scene(Scene.HOME_BASE)).pack(side=tk.LEFT, padx=5)
        

    


        # HomeBaseScene now expects self.clock as an argument
        # ??? WHY
        self.active_scene      = HomeBaseScene(self.root, self.clock)
        self.active_scene_name = Scene.HOME_BASE
        self.clock.update_scene(self.active_scene) # From 'main' - crucial for clock
        print(f"UI: Initial scene set to {self.active_scene_name.value}.")
        self.show_scene(self.active_scene_name) # This will also start game loop if it's HomeBaseScene
        print("UI: show_scene called for initial scene.")

        self.root.mainloop()

    def show_scene(self, scene: Scene):
        print(f"UI: Attempting to show scene: {scene.value}")
        if scene == self.active_scene_name:
            print(f"UI: Scene {scene.value} is already active.")
            return
        if self.active_scene is not None:
            print(f"UI: Destroying previous scene: {self.active_scene_name.value}")
            self.active_scene.destroy()

        if scene is Scene.AMBULANCE:
            # AmbulanceScene needs data_parser, scorekeeper, clock, log, suggest
            self.active_scene = AmbulanceScene(self.root, self.data_fp, self.data_parser, self.scorekeeper, self.clock, self.log, self.suggest)
        elif scene is Scene.FORAGER:
            # ForagerScene needs clock
            self.active_scene = ForagerScene(self.root, self.data_fp, self.data_parser, self.scorekeeper, self.clock, self.log)
        elif scene is Scene.HOME_BASE:
            # HomeBaseScene needs clock
            self.active_scene = HomeBaseScene(self.root, self.clock)
            # self._start_game_time_loop() # Start time loop when HomeBase is activated
        elif scene is Scene.SUPPLY_RUNNER: # From 'main'
            # SupplyRunnerScene needs clock
            self.active_scene = SupplyRunnerScene(self.root, self.clock)
            # self._start_game_time_loop() # Assuming this scene also has a time component
        elif scene is Scene.SUMMARY:
            # SummaryScene needs scorekeeper, data_parser, and ui reference
            self.active_scene = SummaryScene(self.root, self.scorekeeper, self.data_parser, self)
            # self._stop_game_time_loop()
        elif scene is Scene.HISTORICAL_STATS:
            print("UI: Transitioning to Historical Stats Scene.")
            # HistoricalStatsScene needs history_file_path and ui reference
            # Create the path to the history file (same as in scorekeeper)
            import os
            history_file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'game_history.json')
            self.active_scene = HistoricalStatsScene(self.root, history_file_path, self)
            # self._stop_game_time_loop()
        else:
            print(f"UI: Unknown scene type: {scene}")
            return

        self.active_scene_name = scene
        # REMOVE BELOW LATER
        self.clock.update_scene(self.active_scene) # From 'main' - update clock with current active scene
        print(f"UI: Successfully switched to scene: {self.active_scene_name.value}")

    def start_new_day(self):
        """
        Starts a new game day by resetting the scorekeeper and transitioning to home base.
        """
        print("UI: Starting new day...")
        
        # Reset the data parser for the new day (make all data available again)
        if self.data_parser:
            self.data_parser.reset_day_data()
        
        # Reset the scorekeeper for the new day
        self.scorekeeper.reset()
        
        # Reset the clock for the new day
        self.clock.reset_day()
        
        # Transition to home base scene to start the new day
        self.show_scene(Scene.HOME_BASE)
        
        print("UI: New day started successfully.")

    def show_historical_stats(self):
        """
        Transitions to the historical stats scene.
        """
        print("UI: Transitioning to historical stats...")
        self.show_scene(Scene.HISTORICAL_STATS)

    def show_summary(self):
        """
        Transitions to the summary scene at the end of the day.
        """
        print("UI: Day ended, transitioning to summary scene...")
        self.show_scene(Scene.SUMMARY)
