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

# --- NEW: Import the new HistoricalStatsScene (we'll create this file next) ---
from gameplay.historical_stats_scene import HistoricalStatsScene

import datetime # To timestamp saved data

# Removed the __name__ == "__main__" block from here, as main.py is the entry point


class UI(object):
    def __init__(self, data_parser=None, scorekeeper=None, data_fp=None, suggest=None, log=None,
                 db=None, user_id=None, app_id=None): # <--- NEW ARGS HERE
        print("UI: __init__ started.")
        # Base window setup
        w, h = 1280, 800
        self.root = tk.Tk()
        self.root.title("Beaverworks SGAI 2023 - Dead or Alive")
        self.root.geometry(f"{w}x{h}")
        self.root.resizable(False, False)
        print("UI: Tkinter root window created.")

        # Persistent clock
        self.clock = Clock(self.root, w, h, 12, 0)
        print("UI: Clock initialized.")

        # Scene switch buttons
        button_frame = tk.Frame(self.root)
        button_frame.pack(side=tk.TOP, pady=10)
        tk.Button(button_frame, text="Ambulance", command=lambda: self.show_scene(Scene.AMBULANCE)).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Forager", command=lambda: self.show_scene(Scene.FORAGER)).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Home Base", command=lambda: self.show_scene(Scene.HOME_BASE)).pack(side=tk.LEFT, padx=5)
        # You might want to add a button for testing the Historical Stats screen temporarily:
        # tk.Button(button_frame, text="Historical Stats", command=lambda: self.show_scene(Scene.HISTORICAL_STATS)).pack(side=tk.LEFT, padx=5)


        self.data_parser = data_parser
        self.data_fp = data_fp
        self.scorekeeper = scorekeeper
        self.log = log
        self.suggest = suggest

        # --- NEW: Store Firebase related objects ---
        self.db = db
        self.user_id = user_id
        self.app_id = app_id
        print(f"UI: Firebase DB: {'Initialized' if self.db else 'Not Initialized'}, User ID: {self.user_id}, App ID: {self.app_id}")


        self.root.bind("<<StartNewDay>>", self._handle_start_new_day)
        # --- NEW: Bind event from SummaryScene to show historical stats ---
        self.root.bind("<<ShowHistoricalStats>>", self._handle_show_historical_stats)

        self.game_hour = 12
        self.game_minute = 0
        self.day_end_hour = 18
        self.game_time_update_interval_ms = 1000
        self.game_minute_increment_per_interval = 10
        self.game_timer_id = None

        # Initialize the first scene.
        self.active_scene      = AmbulanceScene(self.root, self.data_fp, self.data_parser, self.scorekeeper, self.log, self.suggest)
        self.active_scene_name = Scene.AMBULANCE
        print(f"UI: Initial scene set to {self.active_scene_name.value}.")
        self.show_scene(self.active_scene_name)
        print("UI: show_scene called for initial scene.")

        self._start_game_time_loop()
        print("UI: Game time loop started.")

        print("UI: Calling root.mainloop()...")
        self.root.mainloop()
        print("UI: root.mainloop() exited.")

    def _start_game_time_loop(self):
        print("Game Time Loop: Starting...")
        if self.game_timer_id:
            self.root.after_cancel(self.game_timer_id)
        self.game_timer_id = self.root.after(self.game_time_update_interval_ms, self._update_game_time)
        print(f"Game Time Loop: Day ends at {self.day_end_hour}:00.")


    def _update_game_time(self):
        # Increment game minutes
        self.game_minute += self.game_minute_increment_per_interval
        if self.game_minute >= 60:
            self.game_minute = 0
            self.game_hour += 1

        # Handle hour rollover (e.g., 24:00 becomes 00:00)
        if self.game_hour >= 24:
            self.game_hour = 0

        # Update the visual clock display
        self.clock.update_time(self.game_hour, self.game_minute)
        
        print(f"Game Time: {self.game_hour:02d}:{self.game_minute:02d}")

        # Check for end of day
        if self.game_hour >= self.day_end_hour and self.game_minute >= 0:
            print("End of day reached! Transitioning to Summary Scene.")
            self._stop_game_time_loop() # Stop the timer

            # --- NEW: Save daily stats before showing summary ---
            self._save_daily_stats_to_firestore()

            self.show_scene(Scene.SUMMARY) # Trigger the SummaryScene
        else:
            self.game_timer_id = self.root.after(self.game_time_update_interval_ms, self._update_game_time)

    def _stop_game_time_loop(self):
        print("Game Time Loop: Stopping...")
        if self.game_timer_id:
            self.root.after_cancel(self.game_timer_id)
            self.game_timer_id = None
            print("Game Time Loop: Stopped.")

    # --- NEW METHOD: Save current day's stats to Firestore ---
    def _save_daily_stats_to_firestore(self):
        if not self.db or not self.user_id or not self.app_id:
            print("Firestore not initialized or user ID/app ID missing. Cannot save daily stats.")
            return

        try:
            # Fetch final score and ambulance contents for the day
            # Call get_score() to ensure ambulance contents are processed into 'killed'/'saved'
            final_scores = self.scorekeeper.get_score()
            cumulative_reward = self.scorekeeper.get_cumulative_reward() # Can use this if you want reward too
            ambulance_snapshot = self.scorekeeper.ambulance # Current state of ambulance

            # Prepare data for Firestore document
            timestamp = datetime.datetime.now()
            day_number = len(self.scorekeeper.all_logs) # Assuming all_logs tracks completed days

            daily_stats_data = {
                "timestamp": timestamp,
                "dayNumber": day_number,
                "saved": final_scores.get("saved", 0),
                "killed": final_scores.get("killed", 0),
                "cumulativeReward": cumulative_reward, # Or remove if not needed for graphs
                "ambulanceContents": ambulance_snapshot, # Store as a map
                "gameMode": "user", # Or get from Main.mode if available
                "appId": self.app_id, # Redundant if path includes it, but good to have in document
            }

            # Firestore collection path: /artifacts/{appId}/users/{userId}/{your_collection_name}
            # Collection for daily game stats
            collection_path = f"artifacts/{self.app_id}/users/{self.user_id}/dailyGameStats"
            
            doc_ref = self.db.collection(collection_path).document() # Let Firestore generate document ID
            doc_ref.set(daily_stats_data)
            print(f"Firestore: Daily stats for Day {day_number} saved successfully to {doc_ref.path}")

        except Exception as e:
            print(f"Firestore Error: Failed to save daily stats: {e}")


    def show_scene(self, scene: Scene):
        print(f"UI: Attempting to show scene: {scene.value}")
        if scene == self.active_scene_name:
            print(f"UI: Scene {scene.value} is already active.")
            return
        if self.active_scene is not None:
            print(f"UI: Destroying previous scene: {self.active_scene_name.value}")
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
        # --- NEW: Handle the HISTORICAL_STATS scene ---
        elif scene is Scene.HISTORICAL_STATS:
            print("UI: Transitioning to Historical Stats Scene.")
            # Pass db, user_id, app_id to the HistoricalStatsScene
            self.active_scene = HistoricalStatsScene(self.root, self.db, self.user_id, self.app_id)
            self._stop_game_time_loop() # Ensure game time is stopped if it wasn't already
        else:
            print(f"UI: Unknown scene type: {scene}")
            return

        self.active_scene_name = scene
        print(f"UI: Successfully switched to scene: {self.active_scene_name.value}")

    def _handle_start_new_day(self, event=None):
        print("UI: Handling Start New Day event.")
        # Reset game time for the new day
        self.game_hour = 12
        self.game_minute = 0
        self.clock.update_time(self.game_hour, self.game_minute)

        # Reset the ScoreKeeper for the new day
        if self.scorekeeper:
            self.scorekeeper.reset_day()
        else:
            print("Warning: ScoreKeeper not initialized, cannot reset for new day.")
        
        # Reset the DataParser if it holds any day-specific data
        if self.data_parser:
            self.data_parser.reset_day_data()
        else:
            print("Warning: DataParser not initialized, cannot reset for new day.")

        self.show_scene(Scene.HOME_BASE)

    # --- NEW METHOD: Handler for showing historical stats (triggered by SummaryScene) ---
    def _handle_show_historical_stats(self, event=None):
        print("UI: Received signal to show historical stats.")
        self.show_scene(Scene.HISTORICAL_STATS)