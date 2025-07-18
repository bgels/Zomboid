import tkinter as tk

class HomeBaseScene:
    def __init__(self, root, clock):
        self.root = root
        self.widgets = []
        self.label = tk.Label(root, text="Welcome to Home Base!", font=("Arial", 24))
        self.label.pack(pady=100)
        self.widgets.append(self.label)
        self.clock = clock

    def destroy(self):
        for widget in self.widgets:
            widget.destroy()
