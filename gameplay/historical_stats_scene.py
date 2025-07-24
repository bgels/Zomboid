import tkinter as tk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd
import json
import os
import datetime

class HistoricalStatsScene:
    """
    Displays historical game statistics as graphs, fetched from a local JSON file.
    """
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
        # Ensure new supply columns are numeric, even if they are currently zeros
        df['medical_supplies'] = pd.to_numeric(df['medical_supplies'], errors='coerce').fillna(0)
        df['food_supplies'] = pd.to_numeric(df['food_supplies'], errors='coerce').fillna(0)
        df['tool_supplies'] = pd.to_numeric(df['tool_supplies'], errors='coerce').fillna(0)

        # We will no longer need 'cumulativeReward' if we are not plotting it,
        # but leaving it in the DataFrame won't hurt.
        
        df = df.sort_values(by='dayNumber').reset_index(drop=True)

        self._plot_data(df)

    def _plot_data(self, df):
        """
        Generates and displays plots using matplotlib: Humanoids Saved vs Killed and Supplies Collected.
        """
        # Close existing figure and destroy canvas if re-plotting
        if self.figure_canvas:
            self.figure_canvas.get_tk_widget().destroy()
            plt.close(self.figure_canvas.figure)

        # Create a Matplotlib figure and axes for two subplots
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8), layout='constrained')
        fig.patch.set_facecolor('#ECECEC') # Match Tkinter background

        # Plot 1: Humanoids Saved vs Killed Over Days
        ax1.plot(df['dayNumber'], df['saved'], marker='o', linestyle='-', color='green', label='Humanoids Saved')
        ax1.plot(df['dayNumber'], df['killed'], marker='x', linestyle='--', color='red', label='Humanoids Killed')
        ax1.set_title('Humanoids Saved vs Killed Over Days', fontsize=16, color='#333')
        ax1.set_xlabel('Day Number', fontsize=12, color='#555')
        ax1.set_ylabel('Count', fontsize=12, color='#555')
        ax1.legend()
        ax1.grid(True, linestyle='--', alpha=0.7) # Both horizontal and vertical grid lines
        ax1.set_facecolor('white') # Plot background
        for spine in ax1.spines.values():
            spine.set_edgecolor('#AAA')
            spine.set_linewidth(0.5)

        # Plot 2: Supplies Collected (Bar Graph)
        # For a bar graph, we'll plot the supplies from the *latest* day.
        # If no data is available, plot zeros.
        latest_day_data = df.iloc[-1] if not df.empty else {
            'medical_supplies': 0, 'food_supplies': 0, 'tool_supplies': 0
        }

        supply_types = ['Medical', 'Food', 'Tools']
        supply_counts = [
            latest_day_data['medical_supplies'],
            latest_day_data['food_supplies'],
            latest_day_data['tool_supplies']
        ]
        colors = ['#FFC107', '#4CAF50', '#2196F3'] # Yellow, Green, Blue for supplies

        ax2.bar(supply_types, supply_counts, color=colors)
        ax2.set_title(f'Supplies Collected (Latest Day: Day {int(latest_day_data["dayNumber"])})', fontsize=16, color='#333')
        ax2.set_ylabel('Amount', fontsize=12, color='#555')
        ax2.grid(axis='y', linestyle='--', alpha=0.7) # Only horizontal grid for bar chart
        ax2.set_facecolor('white')
        for spine in ax2.spines.values():
            spine.set_edgecolor('#AAA')
            spine.set_linewidth(0.5)
        # Set y-axis limits to start from 0 and ensure a bit of space above bars
        ax2.set_ylim(bottom=0, top=max(1, max(supply_counts) * 1.2))


        # Embed the Matplotlib figure into the Tkinter window
        self.figure_canvas = FigureCanvasTkAgg(fig, master=self.main_frame)
        canvas_widget = self.figure_canvas.get_tk_widget()
        canvas_widget.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=20, pady=20)
        self.widgets.append(canvas_widget)
        self.figure_canvas.draw()

    def _go_to_home_base(self):
        print("HistoricalStatsScene: Signalling UI to go to Home Base.")
        self.root.event_generate("<<GoToHomeBase>>")

    def destroy(self):
        """
        Destroys all Tkinter widgets and Matplotlib canvas associated with this scene.
        """
        if self.figure_canvas:
            plt.close(self.figure_canvas.figure)
        for widget in self.widgets:
            widget.destroy()
        self.main_frame.destroy()
        print("HistoricalStatsScene: Destroyed.")
