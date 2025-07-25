import tkinter as tk

# WORK IN PROGRESS
class DayCounter:
    """Tiny entry centred at top (527,0)."""
    def __init__(self, parent, x=0, y=0, w=225, h=74):
        self.widgets = []
        ent = tk.Entry(parent, bd=3, bg="#2C2C2C", fg="#E0E0E0", justify="center", state="normal", 
                      font=("Arial", 12, "bold"), relief="raised", readonlybackground="#3A3A3A",
                      insertbackground="#E0E0E0", highlightbackground="#5A5A5A", highlightcolor="#7A7A7A")
        if x == 0 and y == 0:
            ent.pack(side="left", padx=5)
        else:
            ent.place(x=x, y=y, width=w, height=h)
        ent.insert(0, "Day 1")
        ent.config(state="readonly")
        self.widgets.append(ent)

    def set_day(self, n): 
        self.widgets[0].config(state="normal")
        self.widgets[0].delete(0,"end")
        self.widgets[0].insert(0, f"Day {n}")
        self.widgets[0].config(state="readonly")
    def destroy(self):    self.widgets[0].destroy()
