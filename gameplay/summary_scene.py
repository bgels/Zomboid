import tkinter as tk
import os
from PIL import Image, ImageTk

class SummaryScene:
    """
    Represents the end-of-day summary screen in the game.
    Displays player performance and provides options to start a new day or quit.
    """
    def __init__(self, root, scorekeeper, data_parser):
        """
        Initializes the SummaryScene.

        Args:
            root (tk.Tk): The main Tkinter window instance. This is used to
                          create and manage widgets, and to generate custom events.
            scorekeeper (object): An object responsible for tracking game scores
                                  and statistics. This object is expected to
                                  provide methods like `get_score()`,
                                  `get_cumulative_reward()`, and an attribute
                                  like `ambulance` (e.g., a dictionary of counts).
            data_parser (object): An object responsible for managing game data,
                                  potentially used for resetting game state
                                  when a new day begins.
        """
        self.root = root
        self.scorekeeper = scorekeeper
        self.data_parser = data_parser # This object will be needed by the UI controller to reset game data for a new day.
        self.widgets = [] # A list to keep track of all Tkinter widgets created by this scene for easy destruction.

        # Create a main frame that will hold all summary screen elements.
        # It's packed to fill the entire root window.
        self.main_frame = tk.Frame(root, bg="lightgray", width=root.winfo_width(), height=root.winfo_height())
        self.main_frame.pack(fill="both", expand=True)
        self.widgets.append(self.main_frame)

        # Title Label: Displays a prominent "Day Over!" message.
        self.title_label = tk.Label(self.main_frame, text="Day Over!", font=("Arial", 40, "bold"), bg="lightgray")
        self.title_label.pack(pady=50)
        self.widgets.append(self.title_label)

        # Retrieve the final score and other relevant statistics from the provided ScoreKeeper object.
        # It's assumed that `scorekeeper.get_score()` returns a dictionary
        # containing 'saved' and 'killed' counts.
        final_score_data = self.scorekeeper.get_score()
        # final_reward = self.scorekeeper.get_cumulative_reward() # This line is commented out but shows an expected method.

        # Display Summary Statistics using Tkinter Labels.
        # The score is calculated as saved minus killed.
        score_label = tk.Label(self.main_frame, text=f"Total Score: {final_score_data.get('saved', 0) - final_score_data.get('killed', 0)}", font=("Arial", 28), bg="lightgray")
        score_label.pack(pady=10)
        self.widgets.append(score_label)

        # Labels for specific humanoid counts.
        saved_label = tk.Label(self.main_frame, text=f"Humanoids Saved: {final_score_data.get('saved', 0)}", font=("Arial", 20), bg="lightgray")
        saved_label.pack()
        self.widgets.append(saved_label)

        killed_label = tk.Label(self.main_frame, text=f"Humanoids Killed: {final_score_data.get('killed', 0)}", font=("Arial", 20), bg="lightgray")
        killed_label.pack()
        self.widgets.append(killed_label)

        # Display Ambulance contents.
        # It's assumed that `self.scorekeeper.ambulance` is a dictionary
        # (e.g., {"zombie": 0, "injured": 0, "healthy": 0}).
        ambulance_contents_text = "Ambulance Contents: "
        ambulance_counts = self.scorekeeper.ambulance

        # Filter out states with zero counts for a cleaner display.
        content_parts = [f"{count} {state}" for state, count in ambulance_counts.items() if count > 0]
        if content_parts:
            ambulance_contents_text += ", ".join(content_parts)
        else:
            ambulance_contents_text += "Empty"

        ambulance_label = tk.Label(self.main_frame, text=ambulance_contents_text, font=("Arial", 18), bg="lightgray")
        ambulance_label.pack(pady=10)
        self.widgets.append(ambulance_label)

        # Action Buttons: Placed within their own frame for better layout.
        button_frame = tk.Frame(self.main_frame, bg="lightgray")
        button_frame.pack(pady=30)
        self.widgets.append(button_frame)

        # "Start New Day" Button:
        # When clicked, this button generates a custom Tkinter event
        # (`<<StartNewDay>>`). This event is a signal to the main UI controller
        # that the user wishes to begin a new game day. The UI controller
        # will need to listen for and handle this event to switch scenes and
        # reset the game state (e.g., by calling methods on `scorekeeper` and `data_parser`).
        new_day_button = tk.Button(button_frame, text="Start New Day", font=("Arial", 20), command=self._start_new_day)
        new_day_button.pack(side=tk.LEFT, padx=20)
        self.widgets.append(new_day_button)

        # "Quit Game" Button: Directly calls the root window's `quit` method to exit the application.
        quit_button = tk.Button(button_frame, text="Quit Game", font=("Arial", 20), command=root.quit)
        quit_button.pack(side=tk.LEFT, padx=20)
        self.widgets.append(quit_button)

    def _start_new_day(self):
        """
        Internal method to signal the main application to start a new day.
        It generates a custom Tkinter event that the main UI loop should catch.
        """
        # This event will be caught by the main UI controller to manage scene transitions and game resets.
        self.root.event_generate("<<StartNewDay>>")

    def destroy(self):
        """
        Destroys all Tkinter widgets associated with this scene.
        This is crucial for cleaning up the UI when switching to another scene.
        """
        for widget in self.widgets:
            widget.destroy()
        self.main_frame.destroy() # Ensure the main frame is also destroyed.