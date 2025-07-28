# ui_pieces/people_panel.py
import tkinter as tk
from functools import partial
from gameplay.enums import State


# WORK IN PROGRESS
# TODO: Improve layout + size, make sure avaliable actions that can be taken on each humanoid is correct
class PeoplePanel:
    """
    Scrollable roster of survivors.
      panel = PeoplePanel(parent)
      panel.add_humanoid(h)  # call when ambulance saves someone
    """

    def __init__(self, parent, scorekeeper, console=None, x=50, y=225, w=900, h=600):
        self.scorekeeper = scorekeeper
        self.console = console
        
        outer = tk.Frame(parent)
        outer.place(x=x, y=y, width=w, height=h)
        self.canvas = tk.Canvas(outer, highlightthickness=0)
        self.vsb    = tk.Scrollbar(outer, orient="vertical",
                                   command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.vsb.set)

        self.vsb.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)


        self.inner = tk.Frame(self.canvas)
        self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.inner.bind("<Configure>",
                        lambda e: self.canvas.configure(
                            scrollregion=self.canvas.bbox("all")))

        self.widgets = [outer, self.canvas, self.vsb, self.inner]


    def add_humanoid(self, h):
        """Add one Humanoid row to the panel."""
        row = tk.Frame(self.inner, bd=1, relief="ridge", padx=4, pady=2)
        row.pack(fill="x", pady=2)

        # Labels for humanoid data
        tk.Label(row, text=h.get_display_name(), width=20, anchor='w').pack(side="left", padx=14)
        tk.Label(row, text=h.state.value, width=8, anchor='w').pack(side="left", padx=28)
        tk.Label(row, text=h.profession.value, width=12, anchor='w').pack(side="left", padx=30)
        spec = f"Ambulance:{h.ambulance_competency}  Supply Running:{h.supply_running_competency}  Foraging:{h.foraging_competency}"
        tk.Label(row, text=spec, font=("Consolas", 8), width=50, anchor='w').pack(side="left", padx=0)

        # Kick / Kill buttons
       # kill = tk.Button(row, text="Kill", state=("normal" if h.is_zombie() else "disabled"), command=partial(self._kill, h, row))
        kick = tk.Button(row, text="Kick", state=("disabled" if h.is_zombie() else "normal"), command=partial(self._kick, h, row))
        # #kill.pack(side="left", padx=2)
        kick.pack(side="left", padx=2)


    def _kick(self, h, row):
        print("kick", h.get_display_name())
        self.scorekeeper.camp_kick(h)
        if self.console:
            self.console.log(f"[CAMP]: Kicking {h.get_display_name()}...")
        row.destroy()

    def _kill(self, h, row):
        print("kill", h.get_display_name())
        self.scorekeeper.camp_kill(h)
        if self.console:
            self.console.log(f"Executed {h.get_display_name()}")
        row.destroy()

    ## Internal
    def move(self, x, y):
        self.widgets[0].place_configure(x=x, y=y)

    def resize(self, w, h):
        self.widgets[0].place_configure(width=w, height=h)

    def destroy(self):
        for w in self.widgets:
            w.destroy()
        self.widgets.clear()

    def refresh_from_scorekeeper(self):
        """Clear and redraw all humanoids from the scorekeeper."""
        # Clear existing widgets in the inner frame
        for widget in self.inner.winfo_children():
            widget.destroy()

        # Add a header row
        header = tk.Frame(self.inner, bd=1, relief="ridge", padx=4, pady=2)
        header.pack(fill="x", pady=2)
        
        tk.Label(header, text="Name", font=("Helvetica", 10, "bold"), width=15, anchor='w').pack(side="left", padx=12)
        tk.Label(header, text="State", font=("Helvetica", 10, "bold"), width=8, anchor='w').pack(side="left", padx=6)
        tk.Label(header, text="Profession", font=("Helvetica", 10, "bold"), width=12, anchor='w').pack(side="left", padx=22)
        tk.Label(header, text="Competency", font=("Helvetica", 10, "bold"), width=30, anchor='w').pack(side="left", padx=0)


        # Repopulate with current data from scorekeeper
        for h in self.scorekeeper.camp["population"]:
            self.add_humanoid(h)
