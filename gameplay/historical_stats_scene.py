import tkinter as tk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd
import json
import os
import datetime # Not directly used in this scene, but good practice if needed for timestamps

class HistoricalStatsScene:
    """
    Displays historical game statistics as graphs, fetched from a local JSON file.
    Specifically shows Humanoids Saved vs Killed over days.
    """
    def __init__(self, root, history_file_path, ui=None):
        self.root = root
        self.history_file_path = history_file_path
        self.ui = ui  # Reference to the UI object for handling transitions
        self.widgets = []
        self.figure_canvas = None

        print(f"HistoricalStatsScene: Initializing, loading from {self.history_file_path}...")

        self.main_frame = tk.Frame(root, bg="#ECECEC")
        self.main_frame.pack(fill="both", expand=True)
        self.widgets.append(self.main_frame)

        # Check if game is complete (20 days reached)
        game_complete = self.ui and hasattr(self.ui, 'scorekeeper') and self.ui.scorekeeper.day > 20
        
        if game_complete:
            self.title_label = tk.Label(self.main_frame, text="Game Complete! - Final Statistics", font=("Arial", 36, "bold"), bg="#ECECEC", fg="#333")
        else:
            self.title_label = tk.Label(self.main_frame, text="Game History", font=("Arial", 36, "bold"), bg="#ECECEC", fg="#333")
        self.title_label.pack(pady=20)
        self.widgets.append(self.title_label)

        button_frame = tk.Frame(self.main_frame, bg="#ECECEC")
        button_frame.pack(pady=10)
        self.widgets.append(button_frame)

        # --- MODIFIED: "Start New Day" Button ---
        if not game_complete:
            self.start_new_day_button = tk.Button(button_frame, text="Start New Day", font=("Arial", 16),
                                                   command=self._start_new_day, # Call the new method
                                                   bg="#4CAF50", fg="white", relief="raised", padx=10, pady=5)
            self.start_new_day_button.pack(side=tk.LEFT, padx=10)
            self.widgets.append(self.start_new_day_button)
        else:
            # Show a "Game Complete" message instead
            complete_label = tk.Label(button_frame, text="Congratulations! You survived 20 days!", 
                                    font=("Arial", 16, "bold"), bg="#ECECEC", fg="#2E7D32")
            complete_label.pack(side=tk.LEFT, padx=10)
            self.widgets.append(complete_label)

        self.quit_button = tk.Button(button_frame, text="Quit Game", font=("Arial", 16),
                                     command=root.quit,
                                     bg="#f44336", fg="white", relief="raised", padx=10, pady=5)
        self.quit_button.pack(side=tk.LEFT, padx=10)
        self.widgets.append(self.quit_button)

        self.root.after(100, self._load_and_plot_stats)

    def _load_and_plot_stats(self):
        """
        Loads historical data from the local JSON file and then plots it.
        """
        print(f"HistoricalStatsScene: Loading stats from {self.history_file_path}...")
        historical_data = []
        if os.path.exists(self.history_file_path):
            with open(self.history_file_path, 'r') as f:
                try:
                    historical_data = json.load(f)
                    print(f"HistoricalStatsScene: Successfully loaded {len(historical_data)} records.")
                except json.JSONDecodeError:
                    print(f"Error: History file '{self.history_file_path}' is empty or corrupted. Starting fresh.")
                    historical_data = []
        else:
            print("HistoricalStatsScene: History file not found. Starting with no data.")

        if not historical_data:
            msg_label = tk.Label(self.main_frame, text="No historical data found. Play a day to save some stats!", font=("Arial", 18), bg="#ECECEC", fg="#555")
            msg_label.pack(pady=50)
            self.widgets.append(msg_label)
            return

        df = pd.DataFrame(historical_data)
        
        df['saved'] = pd.to_numeric(df['saved'], errors='coerce').fillna(0)
        df['killed'] = pd.to_numeric(df['killed'], errors='coerce').fillna(0)
        df['dayNumber'] = pd.to_numeric(df['dayNumber'], errors='coerce').fillna(0)
        
        df = df.sort_values(by='dayNumber').reset_index(drop=True)
        print(f"HistoricalStatsScene: Dataframe prepared and sorted. Days: {df['dayNumber'].tolist()}")

        self._plot_data(df)

    def _plot_data(self, df):
        """
        Generates and displays the Humanoids Saved vs Killed plot.
        """
        if self.figure_canvas:
            self.figure_canvas.get_tk_widget().destroy()
            plt.close(self.figure_canvas.figure)

        fig, ax = plt.subplots(figsize=(10, 6), layout='constrained')
        fig.patch.set_facecolor('#ECECEC')

        ax.plot(df['dayNumber'], df['saved'], marker='o', linestyle='-', color='green', label='Humanoids Saved')
        ax.plot(df['dayNumber'], df['killed'], marker='x', linestyle='--', color='red', label='Humanoids Killed')
        ax.set_title('Humanoids Saved vs Killed Over Days', fontsize=16, color='#333')
        ax.set_xlabel('Day Number', fontsize=12, color='#555')
        ax.set_ylabel('Count', fontsize=12, color='#555')
        ax.legend()
        ax.grid(True, linestyle='--', alpha=0.7) # Both horizontal and vertical grid lines
        ax.set_facecolor('white')
        for spine in ax.spines.values():
            spine.set_edgecolor('#AAA')
            spine.set_linewidth(0.5)

        ax.xaxis.set_major_locator(plt.MaxNLocator(integer=True))
        
        x_min = df['dayNumber'].min() if not df.empty else 0
        x_max = df['dayNumber'].max() if not df.empty else 1
        if x_min == x_max:
             ax.set_xlim(x_min - 0.5, x_max + 0.5)
        else:
            ax.set_xlim(x_min - 0.1, x_max + 0.1)


        self.figure_canvas = FigureCanvasTkAgg(fig, master=self.main_frame)
        canvas_widget = self.figure_canvas.get_tk_widget()
        canvas_widget.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=20, pady=20)
        self.widgets.append(canvas_widget)
        self.figure_canvas.draw()

    # --- NEW METHOD: To signal starting a new day ---
    def _start_new_day(self):
        """
        Handles the Start New Day button click by calling the UI's start_new_day method.
        """
        print("HistoricalStatsScene: Start New Day button clicked.")
        if self.ui:
            # Check if game is already complete
            if hasattr(self.ui, 'scorekeeper') and self.ui.scorekeeper.day > 20:
                print("HistoricalStatsScene: Game already complete (20 days), cannot start new day.")
                return
            self.ui.start_new_day()
        else:
            print("HistoricalStatsScene: UI reference not available.")

    def destroy(self):
        if self.figure_canvas:
            plt.close(self.figure_canvas.figure)
        for widget in self.widgets:
            widget.destroy()
        self.main_frame.destroy()
        print("HistoricalStatsScene: Destroyed.")

