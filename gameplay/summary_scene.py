import tkinter as tk
import os
from PIL import Image, ImageTk # Keep these if used elsewhere for UI elements
import matplotlib.pyplot as plt # NEW
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg # NEW

class SummaryScene:
    """
    Represents the end-of-day summary screen in the game.
    Displays player performance, including saved/killed humanoids and supplies collected.
    Offers options to start a new day, view historical stats, or quit.
    """
    def __init__(self, root, scorekeeper, data_parser, ui):
        self.root = root
        self.scorekeeper = scorekeeper
        self.data_parser = data_parser 
        self.ui = ui  # Reference to the UI object for handling transitions
        self.widgets = []
        self.supplies_canvas = None # To store the Matplotlib canvas for supplies graph

        # Create a main frame that will hold all summary screen elements and cover the entire window.
        self.main_frame = tk.Frame(root, bg="lightgray")
        self.main_frame.place(x=0, y=0, relwidth=1, relheight=1)  # Cover entire window
        self.main_frame.lift()  # Ensure this frame is on top of everything
        self.widgets.append(self.main_frame)

        # Title Label
        self.title_label = tk.Label(self.main_frame, text="Day Over!", font=("Arial", 40, "bold"), bg="lightgray")
        self.title_label.pack(pady=20) # Reduced pady to make space for graph
        self.widgets.append(self.title_label)

        # Retrieve the final score and other relevant statistics from the provided ScoreKeeper object.
        final_score_data = self.scorekeeper.get_score() 
        final_reward = self.scorekeeper.get_cumulative_reward() 

        # Display Summary Statistics using Tkinter Labels.
        
        # score is currently caculated by just saved - killed, this shouold be changed later to be more complex
        score_label = tk.Label(self.main_frame, text=f"Total Score: {final_score_data.get('saved', 0) - final_score_data.get('killed', 0)}", font=("Arial", 28), bg="lightgray")
        score_label.pack(pady=5)
        self.widgets.append(score_label)

        saved_label = tk.Label(self.main_frame, text=f"Humanoids Saved: {final_score_data.get('saved', 0)}", font=("Arial", 20), bg="lightgray")
        saved_label.pack()
        self.widgets.append(saved_label)

        killed_label = tk.Label(self.main_frame, text=f"Humanoids Killed: {final_score_data.get('killed', 0)}", font=("Arial", 20), bg="lightgray")
        killed_label.pack()
        self.widgets.append(killed_label)

        ambulance_contents_text = "Ambulance Contents: "
        ambulance_counts = self.scorekeeper.ambulance
        
        content_parts = [f"{count} {state}" for state, count in ambulance_counts.items() if isinstance(count, int) and count > 0]
        if content_parts:
            ambulance_contents_text += ", ".join(content_parts)
        else:
            ambulance_contents_text += "Empty"

        ambulance_label = tk.Label(self.main_frame, text=ambulance_contents_text, font=("Arial", 18), bg="lightgray")
        ambulance_label.pack(pady=10)
        self.widgets.append(ambulance_label)

        
        
        # we need to implement this later
        
        # --- NEW: Supplies Collected Bar Graph ---
        # Get actual supplies data from the scorekeeper's camp
        current_day_supplies = {
            "medical_supplies": self.scorekeeper.camp.get("supplies", 0),  # Medical supplies from camp
            "food_supplies": self.scorekeeper.camp.get("food", 0),         # Food supplies from camp
            "tool_supplies": 0,    # Placeholder - could be added to camp later if needed
        }
        self._plot_supplies_bar_graph(current_day_supplies)


        # Action Buttons, change to lambdas here
        button_frame = tk.Frame(self.main_frame, bg="lightgray")
        button_frame.pack(pady=20) # Adjusted pady
        self.widgets.append(button_frame)

        new_day_button = tk.Button(button_frame, text="Start New Day", font=("Arial", 20), command=self._start_new_day,
                                    bg="#4CAF50", fg="white", relief="raised", padx=10, pady=5)
        new_day_button.pack(side=tk.LEFT, padx=15)
        self.widgets.append(new_day_button)

        end_game_button = tk.Button(button_frame, text="End Game (Show History)", font=("Arial", 20), command=self._show_historical_stats,
                                     bg="#2196F3", fg="white", relief="raised", padx=10, pady=5)
        end_game_button.pack(side=tk.LEFT, padx=15)
        self.widgets.append(end_game_button)

        quit_button = tk.Button(button_frame, text="Quit Game", font=("Arial", 20), command=root.quit,
                                bg="#f44336", fg="white", relief="raised", padx=10, pady=5)
        quit_button.pack(side=tk.LEFT, padx=15)
        self.widgets.append(quit_button)


    def _plot_supplies_bar_graph(self, supplies_data):
        """
        Generates and displays a bar graph of collected supplies for the current day.
        """
        # Ensure previous canvas is destroyed if scene is re-initialized (less common for SummaryScene)
        if self.supplies_canvas:
            self.supplies_canvas.get_tk_widget().destroy()
            plt.close(self.supplies_canvas.figure)

        fig, ax = plt.subplots(figsize=(6, 3), facecolor="lightgray") # Smaller figure for embedding
        fig.patch.set_facecolor('lightgray') # Match Tkinter background

        supply_types = ['Medical', 'Food', 'Tools']
        supply_counts = [
            supplies_data.get('medical_supplies', 0),
            supplies_data.get('food_supplies', 0),
            supplies_data.get('tool_supplies', 0)
        ]
        colors = ['#FFC107', '#4CAF50', '#2196F3'] # Yellow, Green, Blue for supplies

        ax.bar(supply_types, supply_counts, color=colors)
        ax.set_title('Supplies Collected (Current Day)', fontsize=14, color='#333')
        ax.set_ylabel('Amount', fontsize=10, color='#555')
        ax.grid(axis='y', linestyle='--', alpha=0.7) # Only horizontal grid for bar chart
        ax.set_facecolor('white')
        for spine in ax.spines.values():
            spine.set_edgecolor('#AAA')
            spine.set_linewidth(0.5)
        # Set y-axis limits to start from 0 and ensure a bit of space above bars
        ax.set_ylim(bottom=0, top=max(1, max(supply_counts) * 1.2)) # Ensure at least 1 for top if all 0

        # Embed the Matplotlib figure into the Tkinter window
        self.supplies_canvas = FigureCanvasTkAgg(fig, master=self.main_frame)
        canvas_widget = self.supplies_canvas.get_tk_widget()
        canvas_widget.pack(side=tk.TOP, fill=tk.BOTH, expand=False, padx=10, pady=10) # No expand=True, smaller size
        self.widgets.append(canvas_widget)
        self.supplies_canvas.draw()

    def _start_new_day(self):
        """
        Handles the Start New Day button click by calling the UI's start_new_day method.
        """
        print("SummaryScene: Start New Day button clicked.")
        if self.ui:
            self.ui.start_new_day()
        else:
            print("SummaryScene: UI reference not available.")

    def _show_historical_stats(self):
        """
        Handles the Show Historical Stats button click by calling the UI's show_historical_stats method.
        """
        print("SummaryScene: Show Historical Stats button clicked.")
        if self.ui:
            self.ui.show_historical_stats()
        else:
            print("SummaryScene: UI reference not available.")

    def destroy(self):
        if self.supplies_canvas:
            self.supplies_canvas.get_tk_widget().destroy()
            plt.close(self.supplies_canvas.figure) # Close the matplotlib figure
        for widget in self.widgets:
            widget.destroy()
        self.main_frame.destroy()
        print("SummaryScene: Destroyed.")

