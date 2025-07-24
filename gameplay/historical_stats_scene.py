import tkinter as tk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd
import json # For loading JSON data
import os # For file paths
import datetime # For handling timestamps

class HistoricalStatsScene:
    """
    Displays historical game statistics as graphs, fetched from a local JSON file.
    """
    # Removed db, user_id, app_id from __init__ as they are not used for local storage
    def __init__(self, root, history_file_path):
        self.root = root
        self.history_file_path = history_file_path
        self.widgets = []
        self.figure_canvas = None

        print(f"HistoricalStatsScene: Initializing, loading from {self.history_file_path}...")

        self.main_frame = tk.Frame(root, bg="#ECECEC")
        self.main_frame.pack(fill="both", expand=True)
        self.widgets.append(self.main_frame)

        self.title_label = tk.Label(self.main_frame, text="Game History", font=("Arial", 36, "bold"), bg="#ECECEC", fg="#333")
        self.title_label.pack(pady=20)
        self.widgets.append(self.title_label)

        button_frame = tk.Frame(self.main_frame, bg="#ECECEC")
        button_frame.pack(pady=10)
        self.widgets.append(button_frame)

        self.back_button = tk.Button(button_frame, text="Back to Home", font=("Arial", 16),
                                     command=self._go_to_home_base,
                                     bg="#4CAF50", fg="white", relief="raised", padx=10, pady=5)
        self.back_button.pack(side=tk.LEFT, padx=10)
        self.widgets.append(self.back_button)

        self.quit_button = tk.Button(button_frame, text="Quit Game", font=("Arial", 16),
                                     command=root.quit,
                                     bg="#f44336", fg="white", relief="raised", padx=10, pady=5)
        self.quit_button.pack(side=tk.LEFT, padx=10)
        self.widgets.append(self.quit_button)

        self.root.after(100, self._load_and_plot_stats) # Use after to not block UI during file load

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

        # Convert timestamps back to datetime objects if needed for sorting,
        # or rely on dayNumber for x-axis. Using dayNumber is simpler here.
        df = pd.DataFrame(historical_data)
        
        # Ensure numerical columns are correctly typed
        df['saved'] = pd.to_numeric(df['saved'], errors='coerce').fillna(0)
        df['killed'] = pd.to_numeric(df['killed'], errors='coerce').fillna(0)
        df['dayNumber'] = pd.to_numeric(df['dayNumber'], errors='coerce').fillna(0)
        df['cumulativeReward'] = pd.to_numeric(df['cumulativeReward'], errors='coerce').fillna(0)
        
        # Sort by dayNumber to ensure chronological order for plotting
        df = df.sort_values(by='dayNumber').reset_index(drop=True)

        self._plot_data(df)

    def _plot_data(self, df):
        """
        Generates and displays plots using matplotlib.
        """
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8), layout='constrained')
        fig.patch.set_facecolor('#ECECEC')

        ax1.plot(df['dayNumber'], df['saved'], marker='o', linestyle='-', color='green', label='Humanoids Saved')
        ax1.plot(df['dayNumber'], df['killed'], marker='x', linestyle='--', color='red', label='Humanoids Killed')
        ax1.set_title('Humanoids Saved vs Killed Over Days', fontsize=16, color='#333')
        ax1.set_xlabel('Day Number', fontsize=12, color='#555')
        ax1.set_ylabel('Count', fontsize=12, color='#555')
        ax1.legend()
        ax1.grid(True, linestyle='--', alpha=0.7)
        ax1.set_facecolor('white')
        for spine in ax1.spines.values():
            spine.set_edgecolor('#AAA')
            spine.set_linewidth(0.5)

        ax2.plot(df['dayNumber'], df['cumulativeReward'], marker='^', linestyle='-', color='blue', label='Cumulative Reward')
        ax2.set_title('Cumulative Reward Over Days', fontsize=16, color='#333')
        ax2.set_xlabel('Day Number', fontsize=12, color='#555')
        ax2.set_ylabel('Reward', fontsize=12, color='#555')
        ax2.legend()
        ax2.grid(True, linestyle='--', alpha=0.7)
        ax2.set_facecolor('white')
        for spine in ax2.spines.values():
            spine.set_edgecolor('#AAA')
            spine.set_linewidth(0.5)

        self.figure_canvas = FigureCanvasTkAgg(fig, master=self.main_frame)
        canvas_widget = self.figure_canvas.get_tk_widget()
        canvas_widget.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=20, pady=20)
        self.widgets.append(canvas_widget)
        self.figure_canvas.draw()

    def _go_to_home_base(self):
        print("HistoricalStatsScene: Signalling UI to go to Home Base.")
        self.root.event_generate("<<GoToHomeBase>>")

    def destroy(self):
        if self.figure_canvas:
            plt.close(self.figure_canvas.figure)
        for widget in self.widgets:
            widget.destroy()
        self.main_frame.destroy()
        print("HistoricalStatsScene: Destroyed.")
