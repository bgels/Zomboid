import tkinter as tk

# WORK IN PROGRESS
class StatusBox:
    def __init__(self, parent, x=807, y=107, w=430, h=223):
        self.widgets = []
        ent = tk.Entry(parent, bg="#D9D9D9", fg="#000716", bd=0)
        ent.place(x=x, y=y, width=w, height=h)
        self.widgets.append(ent)

    def set_text(self, msg): self.widgets[0].delete(0, "end"); self.widgets[0].insert(0, msg)
    def move(self, x, y):    self.widgets[0].place_configure(x=x, y=y)
    def resize(self, w, h):  self.widgets[0].place_configure(width=w, height=h)
    def destroy(self):       self.widgets[0].destroy()
