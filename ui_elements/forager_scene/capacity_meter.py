import math
import tkinter as tk


class ForagerCapacityMeter(object):
    def __init__(self, root, w, h, max_cap):
        self.canvas = tk.Canvas(root, width=300, height=40, bg="#222")
        self.canvas.place(x=950, y=700)  # Place bottom right, same as supply runner
        self.max_cap = max_cap
        self.current = 0
        self.draw_bar()

    def draw_bar(self):
        self.canvas.delete("all")
        percent = min(self.current / self.max_cap, 1.0) if self.max_cap else 0
        bar_length = 250
        bar_height = 30
        fill_length = int(bar_length * percent)
        # Color: green to red
        r = int(56 + (211-56)*percent)
        g = int(142 - (142-47)*percent)
        b = int(60 - (60-47)*percent)
        color = f"#{r:02x}{g:02x}{b:02x}"
        self.canvas.create_rectangle(20, 5, 20+bar_length, 5+bar_height, fill="#444", outline="#888", width=2)
        self.canvas.create_rectangle(20, 5, 20+fill_length, 5+bar_height, fill=color, outline="")
        self.canvas.create_text(150, 20, text=f"{self.current:.1f} / {self.max_cap} lbs", fill="#fff", font=("Arial", 12, "bold"))

    def update_fill(self, current):
        self.current = current
        self.draw_bar()
