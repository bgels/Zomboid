import tkinter as tk
from gameplay.enums import Scene

class TitleScene:
    def __init__(self, parent, nav_callback):
        self.frame = tk.Frame(parent, bg="#222")
        self.frame.pack(fill=tk.BOTH, expand=True)
        self.nav_callback = nav_callback

        title = tk.Label(self.frame, text="Team Zomboid", font=("Arial", 40, "bold"), fg="#fff", bg="#222")
        title.pack(pady=60)

        start_btn = tk.Button(self.frame, text="Start Game", font=("Arial", 20), width=20,
                              command=lambda: self.nav_callback(Scene.HOME_BASE))
        start_btn.pack(pady=20)

        tutorial_btn = tk.Button(self.frame, text="Tutorial", font=("Arial", 20), width=20,
                                 command=lambda: self.nav_callback(Scene.TUTORIAL))
        tutorial_btn.pack(pady=20)

        quit_btn = tk.Button(self.frame, text="Quit", font=("Arial", 20), width=20,
                             command=self.frame.quit)
        quit_btn.pack(pady=20)

    def destroy(self):
        self.frame.destroy() 