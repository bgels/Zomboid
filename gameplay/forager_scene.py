from ui_elements.forager_scene.button_menu import ForagerButtonMenu
from ui_elements.forager_scene.capacity_meter import ForagerCapacityMeter
from ui_elements.forager_scene.game_viewer import ForagerGameViewer
from ui_elements.forager_scene.machine_menu import ForagerMachineMenu
from os.path import join
import threading
import time

class ForagerScene:
    def __init__(self, root, data_fp, data_parser, scorekeeper, clock, log=None):
        print("starting init")
        self.root = root
        self.data_fp = data_fp
        self.data_parser = data_parser
        self.scorekeeper = scorekeeper
        self.log = log
        self.widgets = []
        self.plants = self.data_parser.get_random(1) # <---
        self.clock = clock
        self.cooldown = False
        self.button_menu = ForagerButtonMenu(

                                    root,
                                    [("Skip", lambda: [self.scorekeeper.log_button_press("Skip", "forager"), print("Skip"), self.skip_with_cooldown()]), 
                                    ("Forage", lambda: [self.scorekeeper.log_button_press("Forage", "forager"), print("Forage"), self.forage_with_cooldown()]), 
                                    ("Scram", lambda: [self.scorekeeper.log_button_press("Scram", "forager"), print("Scram"), self.scram_no_cooldown()])]
                                            )
        print("buttons done")
        self.capacity_meter = ForagerCapacityMeter(root, 1280, 800, self.scorekeeper.forager_capacity)
        print("capacity meter done")
        self.game_viewer = ForagerGameViewer(root, 1280, 800, self.data_fp, self.plants)
        print("game viewer done")
        self.machine_menu = ForagerMachineMenu(root, [("Search", lambda: print("Search")), ("Camp", lambda: print("Camp"))])
        print("machine menu done")
        self.widgets.extend([
            self.button_menu.canvas,
            self.capacity_meter.canvas,
            self.game_viewer.canvas,
            self.machine_menu.canvas
        ])
        
        # Initialize UI with current state
        self.update_ui()
        self.disable_buttons()
        
    def update_ui(self):
        self.capacity_meter.update_fill(self.scorekeeper.get_current_capacity(1))

    def get_next(self):
        remaining = len(self.data_parser.unvisited[1])
        if remaining == 0 or self.scorekeeper.remaining_time <= 0:
            pass
        else:
            plants = self.data_parser.get_random(1)
            self.plants = plants
            fp = join(self.data_fp, self.plants.fp)
            self.game_viewer.create_photo(fp)
        self.disable_buttons()

    def skip_with_cooldown(self):
        if self.cooldown:
            return
        print("Skip")
        self.scorekeeper.forager_skip()
        self.update_ui()
        self.get_next()
        # No cooldown for skip

    def forage_with_cooldown(self):
        if self.cooldown:
            return
        print("Forage")
        self.scorekeeper.forager_forage(self.plants)
        self.update_ui()
        self.get_next()
        self.start_cooldown()

    def scram_no_cooldown(self):
        print("Scram")
        self.scorekeeper.forager_scram()
        self.update_ui()
        self.capacity_meter.update_fill(0)

    def start_cooldown(self):
        self.cooldown = True
        self.disable_buttons()
        def cooldown_thread():
            time.sleep(2)  # Reduced from 3 to 2 seconds
            self.cooldown = False
            self.disable_buttons()
        threading.Thread(target=cooldown_thread, daemon=True).start()

    def disable_buttons(self):
        remaining = len(self.data_parser.unvisited[1])
        # Only enable Scram during cooldown
        if self.cooldown:
            for i, button in enumerate(self.button_menu.buttons):
                if i == 2:  # Scram
                    button.config(state="normal")
                else:
                    button.config(state="disabled")
        else:
            self.button_menu.disable_buttons(self.scorekeeper.remaining_time, remaining, self.scorekeeper.at_capacity(1))

    def end_day(self):
        if self.log:
            self.scorekeeper.save_log()
        self.capacity_meter.update_fill(0)
        self.game_viewer.delete_photo(None)
        self.scorekeeper.forager_scram()

    def destroy(self):
        for widget in self.widgets:
            widget.destroy()
        # Auto-scram if not already done
        self.scorekeeper.forager_scram()
