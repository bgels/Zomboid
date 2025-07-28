import tkinter as tk
from ui_elements.supply_runner_scene.button_menu import SupplyRunnerButtonMenu
from ui_elements.supply_runner_scene.capacity_meter import SupplyRunnerCapacityMeter
from ui_elements.supply_runner_scene.game_viewer import SupplyRunnerGameViewer
from ui_elements.supply_runner_scene.machine_menu import SupplyRunnerMachineMenu
import threading
import time
from os.path import join

class SupplyRunnerScene:
    def __init__(self, root, data_fp, data_parser, scorekeeper, log=None, ui=None):
        self.root = root
        self.data_fp = data_fp
        self.data_parser = data_parser
        self.scorekeeper = scorekeeper
        self.log = log
        self.ui = ui
        self.widgets = []
        self.cooldown = False
        self.action_message = ""
        self.action_message_label = None
        self.current_location = None
        self.locations_remaining = len(self.data_parser.unvisited[2])

        # Assign the current supply runner worker (for days-on-job tracking)
        worker = self.scorekeeper.assignments.get("supply_runner")
        if worker:
            self.scorekeeper.assign_supplyrunner(worker)

        # UI Elements
        self.button_menu = SupplyRunnerButtonMenu(
            root,
            [
                ("Skip", self.get_next_location),
                ("Clear All Zombies", self.clear_zombies),
                ("Collect All Items", self.collect_items),
                ("Scram", self.scram)
            ]
        )
        self.widgets.append(self.button_menu.canvas)

        # Action message label (above Clear All Zombies)
        self.action_message_label = tk.Label(root, text="", font=("Arial", 12, "bold"), fg="#D32F2F", bg="#F5F5F5")
        self.action_message_label.place(x=100, y=120)
        self.widgets.append(self.action_message_label)

        # Inventory bar (bottom right)
        self.inventory_canvas = tk.Canvas(root, width=300, height=40, bg="#222")
        self.inventory_canvas.place(x=950, y=700)
        self.widgets.append(self.inventory_canvas)
        self.draw_inventory_bar()

        # Game viewer (centered, 900x400)
        self.game_viewer = SupplyRunnerGameViewer(root, 1400, 700, self.data_fp, None)
        self.game_viewer.canvas.place(x=400, y=150)  # Further right for 1280x900
        self.widgets.append(self.game_viewer.canvas)

        # Machine menu (optional, can be left as is)
        self.machine_menu = SupplyRunnerMachineMenu(root, [("Search", lambda: None), ("Camp", lambda: None)])
        self.widgets.append(self.machine_menu.canvas)

        # Now safe to call:
        self.get_next_location()
        self.update_ui()

    def get_next_location(self):
        if len(self.data_parser.unvisited[2]) == 0 or self.scorekeeper.at_capacity(2):
            self.current_location = None
            return
        self.current_location = self.data_parser.get_random(2)
        self.locations_remaining = len(self.data_parser.unvisited[2])
        # Update image
        fp = join(self.data_fp, self.current_location['filename'])
        self.game_viewer.create_photo(fp)
        # Ensure cooldown is not set by Skip
        self.cooldown = False
        self.update_ui()

    def update_ui(self):
        # Update inventory bar
        self.draw_inventory_bar()
        # Update action message
        self.action_message_label.config(text=self.action_message)
        # Disable/enable buttons
        at_capacity = self.scorekeeper.at_capacity(2)
        for i, button in enumerate(self.button_menu.buttons):
            # Only disable buttons 1 and 2 (Clear All Zombies, Collect All Items) during cooldown
            if self.cooldown and i in [1,2]:
                button.config(state="disabled")
            elif at_capacity and i != 3:
                button.config(state="disabled")
            else:
                button.config(state="normal")
        if at_capacity:
            self.action_message = "Inventory full! Scram to return to base."
            self.action_message_label.config(fg="#D32F2F")
        elif self.cooldown:
            self.action_message_label.config(fg="#1976D2")
        else:
            self.action_message_label.config(fg="#388E3C")
        # Update image if needed
        if self.current_location:
            fp = join(self.data_fp, self.current_location['filename'])
            self.game_viewer.create_photo(fp)
        else:
            self.game_viewer.delete_photo()

    def draw_inventory_bar(self):
        self.inventory_canvas.delete("all")
        weight = self.scorekeeper.supplyrunner["weight"]
        max_weight = self.scorekeeper.supplyrunner_capacity
        percent = min(weight / max_weight, 1.0)
        bar_length = 250
        bar_height = 30
        fill_length = int(bar_length * percent)
        # Color: green to red
        r = int(56 + (211-56)*percent)
        g = int(142 - (142-47)*percent)
        b = int(60 - (60-47)*percent)
        color = f"#{r:02x}{g:02x}{b:02x}"
        self.inventory_canvas.create_rectangle(20, 5, 20+bar_length, 5+bar_height, fill="#444", outline="#888", width=2)
        self.inventory_canvas.create_rectangle(20, 5, 20+fill_length, 5+bar_height, fill=color, outline="")
        self.inventory_canvas.create_text(150, 20, text=f"{weight:.1f} / {max_weight} lbs", fill="#fff", font=("Arial", 12, "bold"))
        item_count = self.scorekeeper.supplyrunner["item_count"]
        self.inventory_canvas.create_text(150, 38, text=f"Items: {item_count}", fill="#fff", font=("Arial", 10))

    def clear_zombies(self):
        if self.cooldown or not self.current_location:
            return
        self.scorekeeper.supplyrunner_clear_zombies(self.current_location)
        self.action_message = "Zombies cleared!!!"
        self.start_cooldown()
        self.update_ui()

    def collect_items(self):
        if self.cooldown or not self.current_location:
            return
        success, msg = self.scorekeeper.supplyrunner_collect(self.current_location)
        self.action_message = msg
        if not success and "Zombies present" in msg:
            # End day immediately
            if self.log:
                self.log.log("[SUPPLY RUNNER]: " + msg)
            if self.ui:
                self.ui.show_summary()
            else:
                self.scorekeeper.end_day()
            return
        self.start_cooldown(post_cooldown=self.get_next_location)
        self.update_ui()

    def scram(self):
        # Scram should never trigger cooldown
        self.cooldown = False
        self.scorekeeper.supplyrunner_scram()
        self.action_message = "Returned to base with supplies."
        self.update_ui()
        # Optionally, transition back to home base or summary
        # if self.root and hasattr(self.root, 'show_scene'):
        #     self.root.show_scene(Scene.HOME_BASE)

    def start_cooldown(self, post_cooldown=None):
        self.cooldown = True
        self.update_ui()
        def cooldown_thread():
            time.sleep(2)  # Reduced from 3 to 2 seconds
            self.cooldown = False
            self.action_message = ""
            if post_cooldown:
                self.root.after(0, post_cooldown)
            self.root.after(0, self.update_ui)
        threading.Thread(target=cooldown_thread, daemon=True).start()

    def destroy(self):
        for widget in self.widgets:
            widget.destroy()
        self.widgets.clear()
        # Auto-scram if not already done
        if not self.scorekeeper.supplyrunner_scrammed:
            self.scorekeeper.supplyrunner_scram()
