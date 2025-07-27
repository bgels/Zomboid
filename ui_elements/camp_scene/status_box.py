import tkinter as tk

# WORK IN PROGRESS
# almost done, time doesnt work just delete it
class StatusBox:
    def __init__(self, parent, scorekeeper=None, x=807, y=107, w=430, h=223):
        self.widgets = []
        self.scorekeeper = scorekeeper
        
        # Main frame
        main_frame = tk.Frame(parent, bg="#D9D9D9")
        main_frame.place(x=x, y=y, width=w, height=h)
        self.widgets.append(main_frame)
        
        # Stats in rows
        self.stat_labels = {}
        
        # Row 1: Resources
        row1 = tk.Frame(main_frame, bg="#D9D9D9")
        row1.pack(fill="x", padx=5, pady=2)
        self.widgets.append(row1)
        
        self.stat_labels["food"] = self._create_stat_box(row1, "Food", "25")
        self.stat_labels["supplies"] = self._create_stat_box(row1, "Supplies", "25")
        
        # Row 2: Population & Morale
        row2 = tk.Frame(main_frame, bg="#D9D9D9")
        row2.pack(fill="x", padx=5, pady=2)
        self.widgets.append(row2)
        
        self.stat_labels["population"] = self._create_stat_box(row2, "Population", "0")
        self.stat_labels["morale"] = self._create_stat_box(row2, "Morale", "50.0")
        
        # Row 3: Day & Time
        row3 = tk.Frame(main_frame, bg="#D9D9D9")
        row3.pack(fill="x", padx=5, pady=2)
        self.widgets.append(row3)
        
        self.stat_labels["day"] = self._create_stat_box(row3, "Day", "1")
        self.stat_labels["time"] = self._create_stat_box(row3, "Time Left", "720")
        
        # Update initially
        self.update_stats()
    
    def _create_stat_box(self, parent, label_text, initial_value):
        frame = tk.Frame(parent, bg="#C0C0C0", relief="sunken", bd=1)
        frame.pack(side="left", fill="both", expand=True, padx=2)
        self.widgets.append(frame)
        
        label = tk.Label(frame, text=label_text, bg="#C0C0C0", font=("Arial", 8, "bold"))
        label.pack()
        self.widgets.append(label)
        
        value_label = tk.Label(frame, text=initial_value, bg="#C0C0C0", font=("Arial", 10))
        value_label.pack()
        self.widgets.append(value_label)
        
        return value_label
    
    def update_stats(self):
        if self.scorekeeper:
            self.stat_labels["food"].config(text=str(self.scorekeeper.camp["food"]))
            self.stat_labels["supplies"].config(text=str(self.scorekeeper.camp["supplies"]))
            self.stat_labels["population"].config(text=str(len(self.scorekeeper.camp["population"])))
            self.stat_labels["morale"].config(text=f"{self.scorekeeper.camp['morale']:.1f}")
            self.stat_labels["day"].config(text=str(self.scorekeeper.day))
            self.stat_labels["time"].config(text=str(self.scorekeeper.remaining_time))

    def set_text(self, msg): 
        # Legacy method - now updates all stats
        self.update_stats()
        
    def move(self, x, y):    self.widgets[0].place_configure(x=x, y=y)
    def resize(self, w, h):  self.widgets[0].place_configure(width=w, height=h)
    def destroy(self):       [w.destroy() for w in self.widgets]
