import tkinter as tk
import os
from PIL import Image, ImageTk # Required for image handling (e.g., clock background)

class SummaryScene:
    """
    Represents the end-of-day summary screen in the game.
    Displays player performance statistics and offers options to
    start a new day, view historical data, or quit the game.
    """
    def __init__(self, root, scorekeeper, data_parser):
        """
        Initializes the SummaryScene.

        Args:
            root (tk.Tk): The main Tkinter window instance.
            scorekeeper (ScoreKeeper): An instance of the ScoreKeeper,
                                       providing end-of-day statistics.
            data_parser (DataParser): An instance of the DataParser,
                                      needed by the UI controller for game resets.
        """
        print("SummaryScene: Initializing...") # Debugging print
        self.root = root
        self.scorekeeper = scorekeeper
        self.data_parser = data_parser 
        self.widgets = [] # List to track all Tkinter widgets for proper destruction

        # --- Main Frame for the Scene ---
        # Packed to fill the entire root window, acting as the scene's container.
        self.main_frame = tk.Frame(root, bg="lightgray", width=root.winfo_width(), height=root.winfo_height())
        self.main_frame.pack(fill="both", expand=True)
        self.widgets.append(self.main_frame)

        # --- Title Label ---
        self.title_label = tk.Label(self.main_frame, text="Day Over!", font=("Arial", 40, "bold"), bg="lightgray")
        self.title_label.pack(pady=50)
        self.widgets.append(self.title_label)

        # --- Retrieve Final Score Statistics ---
        # Calling get_score() here processes any remaining ambulance contents and returns final day stats.
        final_score_data = self.scorekeeper.get_score() 
        final_reward = self.scorekeeper.get_cumulative_reward() # Can be used for display if needed

        # --- Display Summary Statistics ---
        score_label = tk.Label(self.main_frame, text=f"Total Score: {final_score_data.get('saved', 0) - final_score_data.get('killed', 0)}", font=("Arial", 28), bg="lightgray")
        score_label.pack(pady=10)
        self.widgets.append(score_label)

        saved_label = tk.Label(self.main_frame, text=f"Humanoids Saved: {final_score_data.get('saved', 0)}", font=("Arial", 20), bg="lightgray")
        saved_label.pack()
        self.widgets.append(saved_label)

        killed_label = tk.Label(self.main_frame, text=f"Humanoids Killed: {final_score_data.get('killed', 0)}", font=("Arial", 20), bg="lightgray")
        killed_label.pack()
        self.widgets.append(killed_label)
        
        # Display Ambulance contents summary
        ambulance_contents_text = "Ambulance Contents: "
        ambulance_counts = self.scorekeeper.ambulance # Dictionary of humanoid counts in ambulance
        
        # Format the ambulance contents for display, filtering out zero counts
        content_parts = [f"{count} {state}" for state, count in ambulance_counts.items() if count > 0]
        if content_parts:
            ambulance_contents_text += ", ".join(content_parts)
        else:
            ambulance_contents_text += "Empty"

        ambulance_label = tk.Label(self.main_frame, text=ambulance_contents_text, font=("Arial", 18), bg="lightgray")
        ambulance_label.pack(pady=10)
        self.widgets.append(ambulance_label)

        # --- Action Buttons Frame ---
        button_frame = tk.Frame(self.main_frame, bg="lightgray")
        button_frame.pack(pady=30)
        self.widgets.append(button_frame)

        # "Start New Day" Button
        # Generates a custom event for the UI controller to reset game state and start a new day.
        new_day_button = tk.Button(button_frame, text="Start New Day", font=("Arial", 20), command=self._start_new_day,
                                    bg="#4CAF50", fg="white", relief="raised", padx=10, pady=5) # Material Design Green
        new_day_button.pack(side=tk.LEFT, padx=20)
        self.widgets.append(new_day_button)

        # "End Game (Show History)" Button
        # Generates a custom event for the UI controller to switch to the historical stats scene.
        end_game_button = tk.Button(button_frame, text="End Game (Show History)", font=("Arial", 20), command=self._show_historical_stats,
                                     bg="#2196F3", fg="white", relief="raised", padx=10, pady=5) # Material Design Blue
        end_game_button.pack(side=tk.LEFT, padx=20)
        self.widgets.append(end_game_button)

        # "Quit Game" Button
        # Directly calls the root Tkinter window's quit method to close the application.
        quit_button = tk.Button(button_frame, text="Quit Game", font=("Arial", 20), command=root.quit,
                                bg="#f44336", fg="white", relief="raised", padx=10, pady=5) # Material Design Red
        quit_button.pack(side=tk.LEFT, padx=20)
        self.widgets.append(quit_button)


    def _start_new_day(self):
        """
        Internal method to generate the <<StartNewDay>> event.
        This event signals the main UI controller to handle a game reset and new day start.
        """
        print("SummaryScene: Generating <<StartNewDay>> event.") # Debugging print
        self.root.event_generate("<<StartNewDay>>")

    def _show_historical_stats(self):
        """
        Internal method to generate the <<ShowHistoricalStats>> event.
        This event signals the main UI controller to switch to the historical stats scene.
        """
        print("SummaryScene: Generating <<ShowHistoricalStats>> event.") # Debugging print
        self.root.event_generate("<<ShowHistoricalStats>>")

    def destroy(self):
        """
        Destroys all Tkinter widgets associated with this scene for cleanup.
        """
        print("SummaryScene: Destroying widgets.") # Debugging print
        for widget in self.widgets:
            widget.destroy()
        self.main_frame.destroy() # Ensure the main container frame is also destroyed.
