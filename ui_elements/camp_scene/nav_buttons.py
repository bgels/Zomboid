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
        
        # Assignment panels (two)
        self._make_assignment(parent, "ambulance", 400)
        self._make_assignment(parent, "foraging", 519)
        
        # Old random survivor button for debgugging
        self._add_spawn_button(parent, 638)
        self._add_end_day_button(parent, 720)
        
    def _make_assignment(self, parent, role, top):
        frame = tk.Frame(parent, bg="#929292", width=304, height=62)
        frame.place(x=933, y=top)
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

    def _refresh_menu(self, role, var, menu_widget):
        menu = menu_widget["menu"]
        menu.delete(0, "end")
        
        # Add default option
        menu.add_command(label="--select--", 
                        command=lambda: self._assign_none(role, var))
        
        for h in self.scorekeeper.camp_survivors:
            # Skip zombies and corpses - they can't be assigned to roles
            if h.is_zombie() or h.is_corpse():
                continue
                
            label = h.fp.split("/")[-1]
            menu.add_command(label=label,
                             command=lambda humanoid=h, r=role, v=var: self._assign(r, humanoid, v))

    def _assign(self, role, humanoid, tkvar):
        # Check if this humanoid is already assigned to another role
        for other_role, assigned_humanoid in self.scorekeeper.assignments.items():
            if assigned_humanoid == humanoid and other_role != role:
                if self.console:
                    self.console.log(f"Cannot assign {humanoid.fp.split('/')[-1]} to {role}: already assigned to {other_role}")
                return
        
        self.scorekeeper.assignments[role] = humanoid
        tkvar.set(humanoid.fp.split("/")[-1])
        print(f"[ASSIGN] {humanoid.fp} -> {role}")
        if self.console:
            self.console.log(f"Assigned {humanoid.fp.split('/')[-1]} to {role}")

    def _assign_none(self, role, tkvar):
        self.scorekeeper.assignments[role] = None
        tkvar.set("--select--")
        print(f"[ASSIGN] None -> {role}")
        if self.console:
            self.console.log(f"Unassigned {role} role")

    def _add_spawn_button(self, parent, top):
        btn = tk.Button(parent, text="Spawn", command=self._spawn_random)
        btn.place(x=800, y=top, width=75, height=75)
        self.widgets.append(btn)

    def _spawn_random(self):
        from gameplay.humanoid import Humanoid
        import random
        h = Humanoid(fp=f"test_{random.randint(0,9999)}.png", state="healthy")
        if self.scorekeeper:
            self.scorekeeper.ambulance_save(h)
            if self.console:
                self.console.log(f"DEBUG: Spawned new survivor: {h.fp.split('/')[-1]} ({h.state.value}, {h.profession.value})")
            # update active scene panel if present
            if hasattr(self.callback, "__self__") and \
               hasattr(self.callback.__self__, "active_scene") and \
               hasattr(self.callback.__self__.active_scene, "add_survivor"):
                self.callback.__self__.active_scene.add_survivor(h)
    
    def _add_end_day_button(self, parent, top):
        btn = tk.Button(parent, text="End Day", command=self._end_day)
        btn.place(x=800, y=top, width=75, height=40)
        self.widgets.append(btn)

    def _end_day(self): # Debug to end day for now, prolly will change soon
        if self.scorekeeper:
            old_day = self.scorekeeper.day
            self.scorekeeper.end_day()
            print(f"[END DAY] Day {old_day} complete. Now Day {self.scorekeeper.day}")
            if self.console:
                self.console.log(f"=== Day {old_day} Complete ===")
                self.console.log(f"Now starting Day {self.scorekeeper.day}")
                self.console.log(f"Camp Status: {len(self.scorekeeper.camp_survivors)} survivors")
            
            # Update day counter directly if available
            if self.day_counter:
                self.day_counter.set_day(self.scorekeeper.day)
            # Fallback to old method if day_counter not passed directly
            elif hasattr(self.callback, "__self__") and hasattr(self.callback.__self__, "day_counter"):
                self.callback.__self__.day_counter.set_day(self.scorekeeper.day)
                
            # Update status box if we can access it
            if hasattr(self.callback, "__self__") and hasattr(self.callback.__self__, "active_scene") and hasattr(self.callback.__self__.active_scene, "status"):
                self.callback.__self__.active_scene.status.update_stats()


    def destroy(self):
        for w in self.widgets: w.destroy()