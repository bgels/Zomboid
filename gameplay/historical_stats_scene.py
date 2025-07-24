import tkinter as tk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd # For easier data handling from Firestore
from gameplay.enums import Scene # To transition back if needed

class HistoricalStatsScene:
    """
    Displays historical game statistics as graphs, fetched from Firestore.
    """
    def __init__(self, root, db, user_id, app_id):
        self.root = root
        self.db = db
        self.user_id = user_id
        self.app_id = app_id
        self.widgets = [] # To keep track of widgets for destruction
        self.figure_canvas = None # To store the Matplotlib canvas

        print("HistoricalStatsScene: Initializing...")

        # Create a main frame for the historical stats screen
        self.main_frame = tk.Frame(root, bg="#ECECEC") # Lighter grey background
        self.main_frame.pack(fill="both", expand=True)
        self.widgets.append(self.main_frame)

        # Title Label
        self.title_label = tk.Label(self.main_frame, text="Game History", font=("Arial", 36, "bold"), bg="#ECECEC", fg="#333")
        self.title_label.pack(pady=20)
        self.widgets.append(self.title_label)

        # Frame for buttons
        button_frame = tk.Frame(self.main_frame, bg="#ECECEC")
        button_frame.pack(pady=10)
        self.widgets.append(button_frame)

        # Button to go back to Home Base (or a previous menu)
        # This will trigger a custom event that UI can listen to.
        self.back_button = tk.Button(button_frame, text="Back to Home", font=("Arial", 16),
                                     command=self._go_to_home_base,
                                     bg="#4CAF50", fg="white", relief="raised", padx=10, pady=5)
        self.back_button.pack(side=tk.LEFT, padx=10)
        self.widgets.append(self.back_button)

        # Button to quit the application
        self.quit_button = tk.Button(button_frame, text="Quit Game", font=("Arial", 16),
                                     command=root.quit,
                                     bg="#f44336", fg="white", relief="raised", padx=10, pady=5)
        self.quit_button.pack(side=tk.LEFT, padx=10)
        self.widgets.append(self.quit_button)


        # Asynchronously fetch and display data
        self.root.after(100, self._fetch_and_plot_stats) # Use after to not block UI during fetch

    def _fetch_and_plot_stats(self):
        """
        Fetches historical data from Firestore and then plots it.
        """
        print("HistoricalStatsScene: Fetching stats from Firestore...")
        if not self.db or not self.user_id or not self.app_id:
            msg_label = tk.Label(self.main_frame, text="Firestore not available or user/app ID missing. Cannot load history.", font=("Arial", 14), bg="#ECECEC", fg="red")
            msg_label.pack(pady=20)
            self.widgets.append(msg_label)
            print("HistoricalStatsScene: Firestore not ready.")
            return

        try:
            collection_path = f"artifacts/{self.app_id}/users/{self.user_id}/dailyGameStats"
            docs = self.db.collection(collection_path).order_by("timestamp").get() # Order by timestamp for chronological plots

            data = []
            for doc in docs:
                data.append(doc.to_dict())
            
            if not data:
                msg_label = tk.Label(self.main_frame, text="No historical data found.", font=("Arial", 18), bg="#ECECEC", fg="#555")
                msg_label.pack(pady=50)
                self.widgets.append(msg_label)
                print("HistoricalStatsScene: No data found in Firestore collection.")
                return

            df = pd.DataFrame(data)
            print(f"HistoricalStatsScene: Fetched {len(df)} records from Firestore.")
            # Ensure numerical columns are correctly typed
            df['saved'] = pd.to_numeric(df['saved'], errors='coerce').fillna(0)
            df['killed'] = pd.to_numeric(df['killed'], errors='coerce').fillna(0)
            df['dayNumber'] = pd.to_numeric(df['dayNumber'], errors='coerce').fillna(0)
            df['cumulativeReward'] = pd.to_numeric(df['cumulativeReward'], errors='coerce').fillna(0)


            self._plot_data(df)

        except Exception as e:
            error_msg = f"Error loading historical data: {e}"
            print(f"HistoricalStatsScene: {error_msg}")
            msg_label = tk.Label(self.main_frame, text=error_msg, font=("Arial", 14), bg="#ECECEC", fg="red", wraplength=self.root.winfo_width() * 0.8)
            msg_label.pack(pady=20)
            self.widgets.append(msg_label)

    def _plot_data(self, df):
        """
        Generates and displays plots using matplotlib.
        """
        # Create a Matplotlib figure and axes
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8), layout='constrained')
        fig.patch.set_facecolor('#ECECEC') # Match Tkinter background

        # Plot 1: Saved vs Killed Humanoids Over Days
        ax1.plot(df['dayNumber'], df['saved'], marker='o', linestyle='-', color='green', label='Humanoids Saved')
        ax1.plot(df['dayNumber'], df['killed'], marker='x', linestyle='--', color='red', label='Humanoids Killed')
        ax1.set_title('Humanoids Saved vs Killed Over Days', fontsize=16, color='#333')
        ax1.set_xlabel('Day Number', fontsize=12, color='#555')
        ax1.set_ylabel('Count', fontsize=12, color='#555')
        ax1.legend()
        ax1.grid(True, linestyle='--', alpha=0.7)
        ax1.set_facecolor('white') # Plot background
        for spine in ax1.spines.values(): # Make spines visible
            spine.set_edgecolor('#AAA')
            spine.set_linewidth(0.5)

        # Plot 2: Cumulative Reward Over Days
        ax2.plot(df['dayNumber'], df['cumulativeReward'], marker='^', linestyle='-', color='blue', label='Cumulative Reward')
        ax2.set_title('Cumulative Reward Over Days', fontsize=16, color='#333')
        ax2.set_xlabel('Day Number', fontsize=12, color='#555')
        ax2.set_ylabel('Reward', fontsize=12, color='#555')
        ax2.legend()
        ax2.grid(True, linestyle='--', alpha=0.7)
        ax2.set_facecolor('white') # Plot background
        for spine in ax2.spines.values(): # Make spines visible
            spine.set_edgecolor('#AAA')
            spine.set_linewidth(0.5)

        # Embed the Matplotlib figure into the Tkinter window
        self.figure_canvas = FigureCanvasTkAgg(fig, master=self.main_frame)
        canvas_widget = self.figure_canvas.get_tk_widget()
        canvas_widget.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=20, pady=20)
        self.widgets.append(canvas_widget)
        self.figure_canvas.draw() # Draw the canvas

    def _go_to_home_base(self):
        """
        Signals the UI to switch back to the Home Base scene.
        """
        print("HistoricalStatsScene: Signalling UI to go to Home Base.")
        self.root.event_generate("<<GoToHomeBase>>") # Custom event to signal UI

    def destroy(self):
        """
        Destroys all Tkinter widgets and Matplotlib canvas associated with this scene.
        """
        if self.figure_canvas:
            plt.close(self.figure_canvas.figure) # Close the matplotlib figure to free memory
        for widget in self.widgets:
            widget.destroy()
        self.main_frame.destroy()
        print("HistoricalStatsScene: Destroyed.")