import tkinter as tk

# WORK IN PROGRESS
class DayCounter:
    """Tiny entry centred at top (527,0)."""
    def __init__(self, parent, x=0, y=0, w=225, h=74):
        self.widgets = []
        ent = tk.Entry(parent, bd=0, bg="#D9D9D9", fg="#000716", justify="center")
        ent.place(x=x, y=y, width=w, height=h)
        ent.insert(0, "Day 1")
        self.widgets.append(ent)

    def set_day(self, n): self.widgets[0].delete(0,"end"); self.widgets[0].insert(0, f"Day {n}")
    def destroy(self):    self.widgets[0].destroy()
