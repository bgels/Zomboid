import math
import tkinter as tk
from ui_elements.clock import Clock
from gameplay.ambulance_scene import AmbulanceScene
from gameplay.forager_scene import ForagerScene
from gameplay.home_base_scene import HomeBaseScene
from gameplay.supply_runner_scene import SupplyRunnerScene # NEW: from 'main'
from gameplay.enums import Scene
from enum import Enum
from gameplay.summary_scene import SummaryScene
from gameplay.scorekeeper import ScoreKeeper
from endpoints.data_parser import DataParser

from gameplay.historical_stats_scene import HistoricalStatsScene

import datetime
import json
import os

class UI(object):
    def __init__(self, data_parser=None, scorekeeper=None, data_fp=None, suggest=None, log=None):
        print("UI: __init__ started.")
        w, h = 1280, 800
        self.root = tk.Tk()
        self.root.title("Beaverworks SGAI 2023 - Dead or Alive")
        self.root.geometry(f"{w}x{h}")
        self.root.resizable(False, False)
        print("UI: Tkinter root window created.")

        # Persistent clock - ADOPTED from 'main' - now takes Scene and ScoreKeeper
        self.clock = Clock(self.root, w, h, Scene.HOME_BASE, self.scorekeeper)
        print("UI: Clock initialized.")
        
        button_frame = tk.Frame(self.root)
        button_frame.pack(side=tk.TOP, pady=10)
        tk.Button(button_frame, text="Ambulance", command=lambda: self.show_scene(Scene.AMBULANCE)).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Forager", command=lambda: self.show_scene(Scene.FORAGER)).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text = "Supply Runner", command=lambda: self.show_scene(Scene.SUPPLY_RUNNER)).pack(side=tk.LEFT, padx=5) # From 'main'
        tk.Button(button_frame, text="Home Base", command=lambda: self.show_scene(Scene.HOME_BASE)).pack(side=tk.LEFT, padx=5)
        
        self.data_parser = data_parser
        self.data_fp = data_fp
        self.scorekeeper = scorekeeper
        self.log = log
        self.suggest = suggest

        # Path for the local history JSON file - KEPT from HEAD
        self.history_file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'game_history.json')
        print(f"UI: Local game history will be saved to: {self.history_file_path}")

        # Initialize current_game_day_number by checking existing history - KEPT from HEAD
        self.current_game_day_number = self._get_next_available_day_number()
        print(f"UI: Starting game session at Day {self.current_game_day_number}")

        # Event bindings - KEPT from HEAD
        self.root.bind("<<StartNewDay>>", self._handle_start_new_day)
        self.root.bind("<<ShowHistoricalStats>>", self._handle_show_historical_stats)
        self.root.bind("<<GoToHomeBase>>", self._handle_go_to_home_base)

        # Game time management attributes - KEPT from HEAD
        self.game_hour = 12
        self.game_minute = 0
        self.day_end_hour = 18
        self.game_time_update_interval_ms = 1000
        self.game_minute_increment_per_interval = 10
        self.game_timer_id = None

        # Initial active scene - ADOPTED from 'main' - starts with HomeBaseScene
        self.active_scene      = HomeBaseScene(self.root, self.clock)
        self.active_scene_name = Scene.HOME_BASE
        self.clock.update_scene(self.active_scene) # From 'main' - crucial for clock
        print(f"UI: Initial scene set to {self.active_scene_name.value}.")
        self.show_scene(self.active_scene_name) # This will also start game loop if it's HomeBaseScene
        print("UI: show_scene called for initial scene.")

        # The game time loop is now explicitly started when HOME_BASE is shown
        # and stopped when SUMMARY or HISTORICAL_STATS is shown.
        # So, no need to call _start_game_time_loop() here as show_scene(HOME_BASE) handles it.

        print("UI: Calling root.mainloop()...")
        self.root.mainloop()
        print("UI: root.mainloop() exited.")

    def _get_next_available_day_number(self):
        """
        Determines the next available day number based on existing data in the history file.
        This ensures day numbers are continuous across game sessions.
        """
        if os.path.exists(self.history_file_path):
            try:
                with open(self.history_file_path, 'r') as f:
                    historical_data = json.load(f)
                if historical_data and isinstance(historical_data, list):
                    # Find the maximum dayNumber recorded and add 1 for the next day
                    max_day = max(d.get('dayNumber', -1) for d in historical_data)
                    return max_day + 1
            except json.JSONDecodeError:
                print(f"Warning: History file '{self.history_file_path}' is empty or corrupted. Starting day count from 0.")
        return 0 # If file doesn't exist, is empty, or corrupted, start from Day 0

    def _start_game_time_loop(self):
        print("Game Time Loop: Starting...")
        if self.game_timer_id:
            self.root.after_cancel(self.game_timer_id)
        # Pass scorekeeper to clock for time updates
        # Assuming _update_game_time will use self.scorekeeper.update_remaining_time
        self.game_timer_id = self.root.after(self.game_time_update_interval_ms, self._update_game_time)
        print(f"Game Time Loop: Day ends at {self.day_end_hour}:00.")

    def _update_game_time(self):
        # Update game minutes and hours
        self.game_minute += self.game_minute_increment_per_interval
        if self.game_minute >= 60:
            self.game_minute = 0
            self.game_hour += 1

        if self.game_hour >= 24:
            self.game_hour = 0

        # Update ScoreKeeper's remaining_time for internal game logic/action checks
        total_minutes = self.game_hour * 60 + self.game_minute
        # Assuming scorekeeper.shift_len is the total duration of a day in minutes (720 min = 12 hrs)
        remaining_minutes = self.scorekeeper.shift_len - total_minutes # Calculate remaining time
        if remaining_minutes < 0: # Ensure it doesn't go negative if past day end hour
            remaining_minutes = 0
        self.scorekeeper.update_remaining_time(remaining_minutes) # Update ScoreKeeper's internal time

        self.clock.update_time(self.game_hour, self.game_minute) # Update visual clock display
        
        print(f"Game Time: {self.game_hour:02d}:{self.game_minute:02d}, Remaining: {self.scorekeeper.remaining_time} min") # Added remaining time print

        if self.game_hour >= self.day_end_hour and self.game_minute >= 0:
            print("End of day reached! Transitioning to Summary Scene.")
            self._stop_game_time_loop()

            self._save_daily_stats_to_local_file()

            self.show_scene(Scene.SUMMARY)
        else:
            self.game_timer_id = self.root.after(self.game_time_update_interval_ms, self._update_game_time)

    def _stop_game_time_loop(self):
        print("Game Time Loop: Stopping...")
        if self.game_timer_id:
            self.root.after_cancel(self.game_timer_id)
            self.game_timer_id = None
            print("Game Time Loop: Stopped.")

    def _save_daily_stats_to_local_file(self):
        """
        Saves the current day's statistics to the local game_history.json file.
        It reads existing data, appends the new data, and then writes the complete list.
        """
        try:
            final_scores = self.scorekeeper.get_score()
            # Assuming scorekeeper.camp holds medical, food, tools
            camp_snapshot = self.scorekeeper.camp

            timestamp_str = datetime.datetime.now().isoformat()
            
            daily_stats_data = {
                "timestamp": timestamp_str,
                "dayNumber": self.current_game_day_number,
                "saved": final_scores.get("saved", 0),
                "killed": final_scores.get("killed", 0),
                "medical_supplies": camp_snapshot.get("supplies", 0), # Using 'supplies' from camp
                "food_supplies": camp_snapshot.get("food", 0),
                "tool_supplies": 0, # Assuming 'tools' might be a separate key or part of 'supplies'
                                    # If not explicit, keep at 0 or derive if possible
                "gameMode": "user",
            }

            historical_data = []
            if os.path.exists(self.history_file_path):
                with open(self.history_file_path, 'r') as f:
                    try:
                        existing_data = json.load(f)
                        if isinstance(existing_data, list):
                            historical_data = existing_data
                        else:
                            print(f"Warning: History file '{self.history_file_path}' contains invalid format (not a list). Starting new history.")
                    except json.JSONDecodeError:
                        print(f"Warning: History file '{self.history_file_path}' is empty or malformed. Starting new history.")
            
            historical_data.append(daily_stats_data)

            with open(self.history_file_path, 'w') as f:
                json.dump(historical_data, f, indent=4)
            
            print(f"Local Storage: Daily stats for Day {self.current_game_day_number} saved successfully to {self.history_file_path}")

            # Increment the day number for the *next* day of this game session
            self.current_game_day_number += 1 

        except Exception as e:
            print(f"Local Storage Error: Failed to save daily stats: {e}")

    def show_scene(self, scene: Scene):
        print(f"UI: Attempting to show scene: {scene.value}")
        if scene == self.active_scene_name:
            print(f"UI: Scene {scene.value} is already active.")
            return
        if self.active_scene is not None:
            print(f"UI: Destroying previous scene: {self.active_scene_name.value}")
            self.active_scene.destroy()

        if scene is Scene.AMBULANCE:
            # AmbulanceScene now needs a reference to the ScoreKeeper and DataParser based on your project's flow
            self.active_scene = AmbulanceScene(self.root, self.data_fp, self.data_parser, self.scorekeeper, self.clock, self.log, self.suggest)
        elif scene is Scene.FORAGER:
            self.active_scene = ForagerScene(self.root, self.clock)
        elif scene is Scene.HOME_BASE:
            self.active_scene = HomeBaseScene(self.root, self.clock)
            self._start_game_time_loop() # Start time loop when HomeBase is activated
        elif scene is Scene.SUPPLY_RUNNER: # From 'main'
            self.active_scene = SupplyRunnerScene(self.root, self.clock)
            self._start_game_time_loop() # Assuming this scene also has a time component
        elif scene is Scene.SUMMARY:
            self.active_scene = SummaryScene(self.root, self.scorekeeper, self.data_parser)
            self._stop_game_time_loop()
        elif scene is Scene.HISTORICAL_STATS:
            print("UI: Transitioning to Historical Stats Scene.")
            self.active_scene = HistoricalStatsScene(self.root, self.history_file_path)
            self._stop_game_time_loop()
        else:
            print(f"UI: Unknown scene type: {scene}")
            return

        self.active_scene_name = scene
        self.clock.update_scene(self.active_scene) # From 'main' - update clock with current active scene
        print(f"UI: Successfully switched to scene: {self.active_scene_name.value}")

    def _handle_start_new_day(self, event=None):
        print("UI: Handling Start New Day event.")
        # Reset game time for the new day
        self.game_hour = 12
        self.game_minute = 0
        self.clock.update_time(self.game_hour, self.game_minute)
        # Update remaining_time in scorekeeper to reflect new day start
        self.scorekeeper.update_remaining_time(self.scorekeeper.shift_len) 

        if self.scorekeeper:
            self.scorekeeper.reset_day()
        else:
            print("Warning: ScoreKeeper not initialized, cannot reset for new day.")
        
        if self.data_parser:
            self.data_parser.reset_day_data()
        else:
            print("Warning: DataParser not initialized, cannot reset for new day.")

        self.show_scene(Scene.HOME_BASE)

    def _handle_show_historical_stats(self, event=None):
        print("UI: Received signal to show historical stats.")
        self.show_scene(Scene.HISTORICAL_STATS)

    def _handle_go_to_home_base(self, event=None):
        print("UI: Received signal to go to Home Base.")
        self.show_scene(Scene.HOME_BASE)
