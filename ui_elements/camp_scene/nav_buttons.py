import tkinter as tk
from pathlib import Path
from PIL import Image, ImageTk
from gameplay.humanoid import Humanoid
import random

# pls dont change the path, it will explode
_GRAPHICS = Path(__file__).parent / "graphics"


# WORK IN PROGRESS
def _png(name, cache={}):
    if name not in cache:
        cache[name] = ImageTk.PhotoImage(file=_GRAPHICS/name)
    return cache[name]

class NavButtons:
    """
    Three 75×75 image‑buttons at (807,400/519/638) plus grey bars behind.
    """
    def __init__(self, parent, callback, scorekeeper=None, console=None, day_counter=None):
        self.widgets = []
        self.scorekeeper = scorekeeper
        self.callback = callback
        self.console = console
        self.day_counter = day_counter
        
        # Assignment panels (three)
        self._make_assignment(parent, "ambulance", 400)
        self._make_assignment(parent, "foraging", 500)
        self._make_assignment(parent, "supply_runner", 600)
        
        # Initialize all assignment displays
        self.refresh_all_assignments()
        
    def _make_assignment(self, parent, role, top):
        frame = tk.Frame(parent, bg="#929292", width=304, height=62)
        frame.place(x=1000, y=top)
        self.widgets.append(frame)

        label = tk.Label(frame, text=f"{role.title()}:", bg="#929292")
        label.pack(side="left", padx=4)
        self.widgets.append(label)

        var = tk.StringVar(value="--select--")
        menu = tk.OptionMenu(frame, var, "--select--")
        menu.pack(side="left")
        self.widgets.append(menu)

        # rebuild choices every time user clicks
        menu.bind("<Button-1>", lambda e, r=role, v=var, m=menu: self._refresh_menu(r, v, m))

        setattr(self, f"_{role}_var", var)
        setattr(self, f"_{role}_menu", menu)
        
        # Initialize with current assignment if any
        self._update_assignment_display(role, var)

    def _update_assignment_display(self, role, var):
        """Update the dropdown display to show currently assigned humanoid"""
        assigned_humanoid = self.scorekeeper.assignments.get(role)
        if assigned_humanoid and assigned_humanoid in self.scorekeeper.camp["population"]:
            # Check if the assigned humanoid is still alive and in camp
            var.set(assigned_humanoid.get_display_name())
        else:
            # Clear assignment if humanoid is no longer in camp
            if assigned_humanoid:
                self.scorekeeper.assignments[role] = None
            var.set("--select--")

    def _refresh_menu(self, role, var, menu_widget):
        menu = menu_widget["menu"]
        menu.delete(0, "end")
        
        # Add default option
        menu.add_command(label="--select--", 
                        command=lambda: self._assign_none(role, var))
        
        for h in self.scorekeeper.camp["population"]:
            # Skip zombies, corpses, and injured people - they can't be assigned to roles
            if h.is_zombie() or h.is_corpse() or not h.is_healthy():
                continue
                
            label = h.get_display_name()
            menu.add_command(label=label,
                             command=lambda humanoid=h, r=role, v=var: self._assign(r, humanoid, v))
        
        # Update the display to show current assignment
        self._update_assignment_display(role, var)

    def _assign(self, role, humanoid, tkvar):
        # Check if this humanoid is already assigned to another role
        for other_role, assigned_humanoid in self.scorekeeper.assignments.items():
            if assigned_humanoid == humanoid and other_role != role:
                if self.console:
                    self.console.log(f"[CAMP]: WARNING: Cannot assign {humanoid.get_display_name()} to {role}: already assigned to {other_role}")
                return
        
        self.scorekeeper.assignments[role] = humanoid
        tkvar.set(humanoid.get_display_name())
        print(f"[ASSIGN] {humanoid.get_display_name()} -> {role}")
        if self.console:
            self.console.log(f"[CAMP]: User Assigned {humanoid.get_display_name()} to {role}")

    def _assign_none(self, role, tkvar):
        self.scorekeeper.assignments[role] = None
        tkvar.set("--select--")
        print(f"[ASSIGN] None -> {role}")
        if self.console:
            self.console.log(f"[CAMP]: Player has Unassigned {role} role")

    def refresh_all_assignments(self):
        """Refresh all assignment displays to show current assignments"""
        for role in ["ambulance", "foraging", "supply_runner"]:
            var = getattr(self, f"_{role}_var", None)
            if var:
                self._update_assignment_display(role, var)

    def destroy(self):
        for w in self.widgets: w.destroy()