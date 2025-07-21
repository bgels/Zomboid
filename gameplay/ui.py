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
        # Base window setup
        w, h = 1280, 800
        self.root = tk.Tk()
        self.root.title("Beaverworks SGAI 2023 - Dead or Alive")
        self.root.geometry(f"{w}x{h}")
        self.root.resizable(False, False)

        # Persistent clock
        # The Clock object itself doesn't manage time, the UI class will.
        self.clock = Clock(self.root, w, h, 12, 0)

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

        # Bind the custom event from SummaryScene to a handler method
        self.root.bind("<<StartNewDay>>", self._handle_start_new_day)

        # --- NEW GAME TIME MANAGEMENT ATTRIBUTES ---
        self.game_hour = 12 # Start of the day (e.g., 12 PM or 12 AM, adjust as needed)
        self.game_minute = 0
        self.day_end_hour = 18 # Example: Day ends at 6 PM (18:00)
        self.game_time_update_interval_ms = 1000 # Update game time every 1000 ms (1 second real time)
                                                 # This could represent 1 game minute or more.
        self.game_minute_increment_per_interval = 10 # Example: Each real second advances game time by 10 minutes
        self.game_timer_id = None # To store the ID of the root.after() call for cancellation

        # Initialize the first scene.
        self.active_scene      = AmbulanceScene(self.root, self.data_fp, self.data_parser, self.scorekeeper, self.log, self.suggest)
        self.active_scene_name = Scene.AMBULANCE
        self.show_scene(self.active_scene_name)

        # Start the game time loop
        self._start_game_time_loop() # <--- NEW LINE

        self.root.mainloop()

    def _start_game_time_loop(self):
        """Starts the periodic update of game time and the clock display."""
        # Cancel any existing timer to prevent multiple loops running
        if self.game_timer_id:
            self.root.after_cancel(self.game_timer_id)

        # Schedule the _update_game_time method to run after the specified interval
        self.game_timer_id = self.root.after(self.game_time_update_interval_ms, self._update_game_time)
        print(f"Game time loop started. Day ends at {self.day_end_hour}:00.")


    def _update_game_time(self):
        """
        Increments game time, updates the clock display, and checks for end-of-day.
        This method is called periodically by root.after().
        """
        # Increment game minutes
        self.game_minute += self.game_minute_increment_per_interval
        if self.game_minute >= 60:
            self.game_minute = 0
            self.game_hour += 1

        # Handle hour rollover (e.g., 24:00 becomes 00:00)
        if self.game_hour >= 24:
            self.game_hour = 0 # Or handle multiple days if your game supports it

        # Update the visual clock display
        self.clock.update_time(self.game_hour, self.game_minute)
        
        print(f"Game Time: {self.game_hour:02d}:{self.game_minute:02d}") # For debugging

        # Check for end of day
        if self.game_hour >= self.day_end_hour and self.game_minute >= 0: # Day ends at or after day_end_hour
            print("End of day reached! Transitioning to Summary Scene.")
            self._stop_game_time_loop() # Stop the timer
            self.show_scene(Scene.SUMMARY) # Trigger the SummaryScene
        else:
            # Reschedule this method to run again if the day hasn't ended
            self.game_timer_id = self.root.after(self.game_time_update_interval_ms, self._update_game_time)

    def _stop_game_time_loop(self):
        """Stops the periodic game time updates."""
        if self.game_timer_id:
            self.root.after_cancel(self.game_timer_id)
            self.game_timer_id = None
            print("Game time loop stopped.")

    def show_scene(self, scene: Scene):
        """
        Switches to and displays the specified game scene.
        Destroys the current scene's widgets before loading the new one.
        """
        if scene == self.active_scene_name:
            return
        if self.active_scene is not None:
            self.active_scene.destroy()

        # Instantiate the new scene based on the provided scene enum
        if scene is Scene.AMBULANCE:
            self.active_scene = AmbulanceScene(self.root, self.data_fp, self.data_parser, self.scorekeeper, self.log, self.suggest)
        elif scene is Scene.FORAGER:
            # If ForagerScene needs scorekeeper/data_parser later, you'd add them here
            self.active_scene = ForagerScene(self.root)
        elif scene is Scene.HOME_BASE:
            # If HomeBaseScene needs scorekeeper/data_parser later, you'd add them here
            self.active_scene = HomeBaseScene(self.root)
            # When returning to Home Base, restart the game time loop
            self._start_game_time_loop() # <--- NEW: Restart time when starting a new day
        elif scene is Scene.SUMMARY:
            self.active_scene = SummaryScene(self.root, self.scorekeeper, self.data_parser)
            self._stop_game_time_loop() # <--- NEW: Stop time when showing summary
        else:
            print(f"Unknown scene type: {scene}")
            return

        self.active_scene_name = scene

    def _handle_start_new_day(self, event=None):
        """
        Handles the custom event triggered by SummaryScene's "Start New Day" button.
        Resets game state for a new day and switches back to the HOME_BASE scene.
        """
        print("Starting a new day...")
        
        # Reset game time for the new day
        self.game_hour = 12 # Reset to start of day
        self.game_minute = 0
        self.clock.update_time(self.game_hour, self.game_minute) # Update clock display immediately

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

        # Switch back to the initial game scene (HOME_BASE)
        # This will also restart the game time loop via the show_scene method
        self.show_scene(Scene.HOME_BASE)