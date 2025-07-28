import tkinter as tk

# WORK IN PROGRESS
class ConsoleLog:
    """Scroll‑able text box beneath PeoplePanel."""
    def __init__(self, parent, x=25, y=0, w=450, h=200, scorekeeper=None):
        self.widgets = []
        self.scorekeeper = scorekeeper  # Reference to scorekeeper for history tracking
        frame = tk.Frame(parent)
        
        # If parent is a frame (not root window), pack instead of place
        if x == 0 and y == 0:
            frame.pack(fill="both", expand=True)
        else:
            frame.place(x=x, y=y, width=w, height=h)
            
        txt = tk.Text(frame, state="disabled", bg="#000000", fg="#00FF00", bd=0, font=("Consolas", 8), wrap=tk.WORD)
        vs  = tk.Scrollbar(frame, command=txt.yview)
        txt.configure(yscrollcommand=vs.set)
        txt.pack(side="left", fill="both", expand=True)
        vs.pack(side="right", fill="y")
        self.widgets += [frame, txt, vs]
        self._text = txt
        
        # Log startup message
        self.log("=== Camp Management System Online ===")

    def log(self, line: str):
        self._text.configure(state="normal")
        self._text.insert("end", line + "\n")
        self._text.see("end")
        self._text.configure(state="disabled")
        
        # Track console message in scorekeeper if available
        if self.scorekeeper:
            self.scorekeeper.log_console_message(line)

    def move(self, x, y): self.widgets[0].place_configure(x=x, y=y)
    def resize(self, w, h): self.widgets[0].place_configure(width=w, height=h)
    def destroy(self):      
        # Save any remaining console history before destroying
        if self.scorekeeper:
            self.scorekeeper.save_final_console_history()
        [w.destroy() for w in self.widgets]
