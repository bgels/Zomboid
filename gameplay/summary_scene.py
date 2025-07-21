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
        self.data_parser = data_parser 
        self.widgets = [] 

        # main frame that will hold all summary screen elements.
        self.main_frame = tk.Frame(root, bg="lightgray", width=root.winfo_width(), height=root.winfo_height())
        self.main_frame.pack(fill="both", expand=True)
        self.widgets.append(self.main_frame)
        self.title_label = tk.Label(self.main_frame, text="Day Over!", font=("Arial", 40, "bold"), bg="lightgray")
        self.title_label.pack(pady=50)
        self.widgets.append(self.title_label)

        # Retrieve the final score and other relevant statts
        final_score_data = self.scorekeeper.get_score()

        # The score is calculated as saved minus killed.
        score_label = tk.Label(self.main_frame, text=f"Total Score: {final_score_data.get('saved', 0) - final_score_data.get('killed', 0)}", font=("Arial", 28), bg="lightgray")
        score_label.pack(pady=10)
        self.widgets.append(score_label)

        saved_label = tk.Label(self.main_frame, text=f"Humanoids Saved: {final_score_data.get('saved', 0)}", font=("Arial", 20), bg="lightgray")
        saved_label.pack()
        self.widgets.append(saved_label)

        killed_label = tk.Label(self.main_frame, text=f"Humanoids Killed: {final_score_data.get('killed', 0)}", font=("Arial", 20), bg="lightgray")
        killed_label.pack()
        self.widgets.append(killed_label)

        # Display Ambulance contents here
        ambulance_contents_text = "Ambulance Contents: "
        ambulance_counts = self.scorekeeper.ambulance

        # Filter out states with zero counts, will help it look cleaner
        content_parts = [f"{count} {state}" for state, count in ambulance_counts.items() if count > 0]
        if content_parts:
            ambulance_contents_text += ", ".join(content_parts)
        else:
            ambulance_contents_text += "Empty"

        ambulance_label = tk.Label(self.main_frame, text=ambulance_contents_text, font=("Arial", 18), bg="lightgray")
        ambulance_label.pack(pady=10)
        self.widgets.append(ambulance_label)

        button_frame = tk.Frame(self.main_frame, bg="lightgray")
        button_frame.pack(pady=30)
        self.widgets.append(button_frame)

        # lets user start a new day or quit the game
        new_day_button = tk.Button(button_frame, text="Start New Day", font=("Arial", 20), command=self._start_new_day)
        new_day_button.pack(side=tk.LEFT, padx=20)
        self.widgets.append(new_day_button)
        quit_button = tk.Button(button_frame, text="Quit Game", font=("Arial", 20), command=root.quit)
        quit_button.pack(side=tk.LEFT, padx=20)
        self.widgets.append(quit_button)

    def _start_new_day(self):
        """
        Internal method to signal the main application to start a new day.
        It generates a custom Tkinter event that the main UI loop should catch.
        """
  
        self.root.event_generate("<<StartNewDay>>")

    def destroy(self):
        """
        Destroys all Tkinter widgets associated with this scene.
        This is crucial for cleaning up the UI when switching to another scene.
        """
        for widget in self.widgets:
            widget.destroy()
        self.main_frame.destroy() 