import tkinter as tk
from gameplay.enums import Scene

class TutorialScene:
    def __init__(self, parent, nav_callback):
        self.frame = tk.Frame(parent, bg="#111")
        self.frame.pack(fill=tk.BOTH, expand=True)
        self.nav_callback = nav_callback
        self.page = 0
        self.content = [
            "Welcome to Team Zomboid!\n\nThis is a silly game about surviving the apocalypse.",
            "Use the Ambulance to save survivors. Avoid zombies!",
            "Send the Forager to gather food. Watch out for bad plants.",
            "Send the Supply Runner to collect supplies. Remember to clear the area of zombies first!",
            "Look out for humans being deceptive and underpreforming.\n\nOne sign is that they aren't getting better at their job day after day.",
            "Try to min max your score and have fun with it!\n\nGood luck! Click Start to begin your adventure."
        ]

        self.label = tk.Label(self.frame, text=self.content[self.page], font=("Arial", 18), bg="#111", fg="#fff", wraplength=900, justify="center")
        self.label.pack(pady=60)

        btn_frame = tk.Frame(self.frame, bg="#111")
        btn_frame.pack(pady=20)

        self.back_btn = tk.Button(btn_frame, text="Back", font=("Arial", 14), command=self.prev_page, bg="#222", fg="#fff", activebackground="#333", activeforeground="#fff", disabledforeground="#444")
        self.back_btn.grid(row=0, column=0, padx=10)
        self.next_btn = tk.Button(btn_frame, text="Next", font=("Arial", 14), command=self.next_page, bg="#222", fg="#fff", activebackground="#333", activeforeground="#fff", disabledforeground="#444")
        self.next_btn.grid(row=0, column=1, padx=10)
        self.start_btn = tk.Button(btn_frame, text="Start Game", font=("Arial", 14),
                                   command=lambda: self.nav_callback(Scene.HOME_BASE), bg="#222", fg="#fff", activebackground="#333", activeforeground="#fff", disabledforeground="#444")
        self.start_btn.grid(row=0, column=2, padx=10)

        self.update_buttons()

    def next_page(self):
        if self.page < len(self.content) - 1:
            self.page += 1
            self.label.config(text=self.content[self.page])
        self.update_buttons()

    def prev_page(self):
        if self.page > 0:
            self.page -= 1
            self.label.config(text=self.content[self.page])
        self.update_buttons()

    def update_buttons(self):
        if self.page > 0:
            self.back_btn.config(state="normal", bg="#222", fg="black")
        else:
            self.back_btn.config(state="disabled", bg="#444", fg="black")
        if self.page < len(self.content) - 1:
            self.next_btn.config(state="normal", bg="#222", fg="black")
        else:
            self.next_btn.config(state="disabled", bg="#444", fg="black")
        if self.page == len(self.content) - 1:
            self.start_btn.config(state="normal", bg="#222", fg="black")
        else:
            self.start_btn.config(state="disabled", bg="#444", fg="black")

    def destroy(self):
        self.frame.destroy() 