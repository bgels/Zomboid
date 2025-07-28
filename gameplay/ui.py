from logging import root
import math
import tkinter as tk

from ui_elements.clock import Clock
from ui_elements.camp_scene.console_log import ConsoleLog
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

from gameplay.title_scene import TitleScene
from gameplay.tutorial_scene import TutorialScene


# to do
# clock should be on top nav bar
# time management should be in scorekeeper

from ui_elements.camp_scene.day_counter   import DayCounter
from ui_elements.camp_scene.console_log   import ConsoleLog


def on_click(event): # This function is bound to mouse click events on the root window.
    # event.x, event.y  coords relative to the widget
    # event.x_root, event.y_root  coords relative to the screen
    print(f"Click at  widget=({event.x}, {event.y})   screen=({event.x_root}, {event.y_root})")
    
    
class UI(object):
    def __init__(self, data_parser=None, scorekeeper=None, data_fp=None, suggest=None, log=None):
        # Base window setup
        w, h = 1280, 900
        self.root = tk.Tk()
        
        # Set 2x scaling for the entire application
        self.root.tk.call('tk', 'scaling', 1.5)
        
        self.root.title("Beaverworks SGAI 2025 - Project Zomboid")
        self.root.geometry(f"{w}x{h}")
        self.root.resizable(False, False)


        self.top_bar = tk.Frame(self.root, height=80, background="#2C2C2C")
        self.top_bar.pack(side=tk.TOP, fill=tk.X)
        self.top_bar.pack_propagate(False)
        
        self.topbar_bg = tk.PhotoImage(file="gameplay/bgtop.png")
        self.bg_label = tk.Label(self.top_bar, image=self.topbar_bg)
        self.bg_label.place(x=-10, y=0, relwidth=1, relheight=1)
        self.day_counter = DayCounter(self.bg_label, x=10, y=15, w=120, h=30)
        
        # Navigation buttons placed directly on background
        self.btn_home = tk.Button(self.bg_label, text="Home Base", command=lambda: self.show_scene(Scene.HOME_BASE),
                           relief="flat", bd=0, highlightthickness=0, takefocus=False, 
                           activebackground="white", activeforeground="black", bg="white", fg="black")
        self.btn_home.place(x=149, y=27, width=74, height=40)
        
        self.btn_ambulance = tk.Button(self.bg_label, text="Ambulance", command=lambda: self.show_scene(Scene.AMBULANCE),
                                relief="flat", bd=0, highlightthickness=0, takefocus=False,
                                activebackground="white", activeforeground="black", bg="white", fg="black")
        self.btn_ambulance.place(x=241, y=24, width=75, height=40)
        
        self.btn_forager = tk.Button(self.bg_label, text="Forager", command=lambda: self.show_scene(Scene.FORAGER),
                              relief="flat", bd=0, highlightthickness=0, takefocus=False,
                              activebackground="white", activeforeground="black", bg="white", fg="black")
        self.btn_forager.place(x=330, y=25, width=55, height=40)
        
        self.btn_supply_runner = tk.Button(self.bg_label, text="Supply Runner", command=lambda: self.show_scene(Scene.SUPPLY_RUNNER),
                                    relief="flat", bd=0, highlightthickness=0, takefocus=False,
                                    activebackground="white", activeforeground="black", bg="white", fg="black")
        self.btn_supply_runner.place(x=400, y=27, width=85, height=40)
        
        # Console log placed directly on background
        self.console = ConsoleLog(self.bg_label, x=500, y=5, w=500, h=70, scorekeeper=scorekeeper)
        
        # Clock placed directly on background
        self.clock = Clock(self.bg_label, 200, 70, None, scorekeeper)

        self.data_parser = data_parser
        self.data_fp = data_fp
        self.scorekeeper = scorekeeper
        self.log = log
        self.suggest = suggest
        # ----------------------------------------------------
        
        # Set UI reference in scorekeeper for end-of-day transitions
        if self.scorekeeper:
            self.scorekeeper.set_ui(self)
            self.scorekeeper.set_console(self.console)  # Add console reference
            # Initialize day counter with current day
            self.day_counter.set_day(self.scorekeeper.day)
        
        # tk.Button(button_frame, text = "Supply Runner", command=lambda: self.show_scene(Scene.SUPPLY_RUNNER)).pack(side=tk.LEFT, padx=5)
    
        # Scenes now live in their own content frame, so top nav buttons can be persistent over scenes
        self.content_frame = tk.Frame(self.root, bg='black') # Set a background color for debugging
        self.content_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # HomeBaseScene now expects self.clock as an argument
        # ??? WHY
        self.active_scene      = TitleScene(self.content_frame, self.show_scene)
        self.active_scene_name = Scene.TITLE
        # Pause the clock immediately on the title screen
        if hasattr(self.clock, 'pause'):
            self.clock.pause()
        self.clock.update_scene(self.active_scene)
        print(f"UI: Initial scene set to {self.active_scene_name.value}.")
        self.show_scene(self.active_scene_name)
        print("UI: show_scene called for initial scene.")

        
        
        # DEBUGGING
        # Coordinate logging 
        self.root.bind("<Button-1>", on_click)
        
        # Keyboard shortcuts for scene switching
        self.root.bind("<Key-1>", lambda e: self.handle_key_shortcut(Scene.HOME_BASE))
        self.root.bind("<Key-2>", lambda e: self.handle_key_shortcut(Scene.AMBULANCE))
        self.root.bind("<Key-3>", lambda e: self.handle_key_shortcut(Scene.FORAGER))
        self.root.bind("<Key-4>", lambda e: self.handle_key_shortcut(Scene.SUPPLY_RUNNER))
        
        # Make sure the window can receive key events
        self.root.focus_set()
        
        ####
        self.root.mainloop()

    def show_scene(self, scene: Scene):
        print(f"UI: Attempting to show scene: {scene.value}")
        
        # Don't destroy and recreate if the scene is already active
        if scene == self.active_scene_name and self.active_scene is not None:
            print(f"UI: Scene {scene.value} is already active.")
            # If it's the home base, just refresh the panels
            if scene == Scene.HOME_BASE:
                self.active_scene.refresh_people_panel()
            return

        if self.active_scene is not None:
            print(f"UI: Destroying previous scene: {self.active_scene_name.value}")
            self.active_scene.destroy()

        # Restore the top bar for all scenes except SUMMARY
        if scene != Scene.SUMMARY:
            self.top_bar.pack(side=tk.TOP, fill=tk.X, before=self.content_frame)

        # Re-raise the top bar to ensure it's not obscured (only if it's visible)
        if scene != Scene.SUMMARY:
            self.top_bar.lift()

        # Pause clock ticking on TITLE and TUTORIAL scenes
        if scene in [Scene.TITLE, Scene.TUTORIAL]:
            if hasattr(self.clock, 'pause'):
                self.clock.pause()
        else:
            if hasattr(self.clock, 'resume'):
                self.clock.resume()

        if scene is Scene.TITLE:
            self.active_scene = TitleScene(self.content_frame, self.show_scene)
        elif scene is Scene.TUTORIAL:
            self.active_scene = TutorialScene(self.content_frame, self.show_scene)
        elif scene is Scene.AMBULANCE:
            # AmbulanceScene needs data_parser, scorekeeper, log, suggest
            self.active_scene = AmbulanceScene(self.content_frame, self.data_fp, self.data_parser, self.scorekeeper, self.log, self.suggest)
        elif scene is Scene.FORAGER:
            # ForagerScene needs clock
            self.active_scene = ForagerScene(self.root, self.data_fp, self.data_parser, self.scorekeeper, self.clock, self.log)
        elif scene is Scene.HOME_BASE:
            # HomeBaseScene
            self.active_scene = HomeBaseScene(self.content_frame, self.scorekeeper, nav_callback=self.show_scene, console=self.console, day_counter=self.day_counter)
            # Update day counter when switching to home base
            self.day_counter.set_day(self.scorekeeper.day)
            # Refresh the people panel to show any newly saved survivors
            self.active_scene.refresh_people_panel()
        elif scene is Scene.SUPPLY_RUNNER: # From 'main'
            # SupplyRunnerScene
            self.active_scene = SupplyRunnerScene(self.content_frame, self.data_fp, self.data_parser, self.scorekeeper, self.log, self)
        elif scene is Scene.SUMMARY:
            # Hide the top bar for full-screen summary
            self.top_bar.pack_forget()
            # SummaryScene needs scorekeeper, data_parser, and ui reference
            self.active_scene = SummaryScene(self.root, self.scorekeeper, self.data_parser, self)
        elif scene is Scene.HISTORICAL_STATS:
            print("UI: Transitioning to Historical Stats Scene.")
            # HistoricalStatsScene needs history_file_path and ui reference
            import os
            history_file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'game_history.json')
            self.active_scene = HistoricalStatsScene(self.root, history_file_path, self)
        else:
            print(f"UI: Unknown scene type: {scene}")
            return

        self.active_scene_name = scene
        self.clock.update_scene(self.active_scene)
        print(f"UI: Successfully switched to scene: {self.active_scene_name.value}")

    def start_new_day(self):
        """
        Starts a new game day by resetting the scorekeeper and transitioning to home base.
        """
        print("UI: Starting new day...")
        
        #  20-day limit
        if self.scorekeeper.day > 20:
            print("UI: Game complete - 20 days reached, showing historical stats")
            self.show_historical_stats()
            return
        
        # Restore the top bar if it was hidden (e.g., from summary screen)
        self.top_bar.pack(side=tk.TOP, fill=tk.X, before=self.content_frame)
        
        # Reset the data parser for the new day (make all data available again)
        if self.data_parser:
            self.data_parser.reset_day_data()
        
        # Reset the scorekeeper for the new day
        self.scorekeeper.reset()
        
        # Reset the clock for the new day
        self.clock.reset_day()
        
        # Update the day counter to show current day
        self.day_counter.set_day(self.scorekeeper.day)
        
        # Transition to home base scene to start the new day
        self.show_scene(Scene.HOME_BASE)
        
        print("UI: New day started successfully.")

    def show_historical_stats(self):
        """
        Transitions to the historical stats scene.
        """
        print("UI: Transitioning to historical stats...")
        
        # Restore the top bar if it was hidden (e.g., from summary screen)
        self.top_bar.pack(side=tk.TOP, fill=tk.X, before=self.content_frame)
        
        self.show_scene(Scene.HISTORICAL_STATS)

    def show_summary(self):
        """
        Transitions to the summary scene at the end of the day.
        """
        print("UI: Day ended, transitioning to summary scene...")
        self.show_scene(Scene.SUMMARY)
    
    def handle_key_shortcut(self, target_scene: Scene):
        """
        Handles keyboard shortcuts for scene switching.
        Only allows switching if not in summary or historical stats scenes.
        """
        # Don't allow scene switching during summary or historical stats
        if self.active_scene_name in [Scene.SUMMARY, Scene.HISTORICAL_STATS]:
            print(f"UI: Key shortcut ignored - currently in {self.active_scene_name.value} scene")
            return
        
        # Switch to the target scene
        print(f"UI: Key shortcut pressed - switching to {target_scene.value}")
        self.show_scene(target_scene)
