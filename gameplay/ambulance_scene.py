from ui_elements.ambulance_scene.button_menu import AmbulanceButtonMenu
from ui_elements.ambulance_scene.capacity_meter import AmbulanceCapacityMeter
from ui_elements.ambulance_scene.game_viewer import AmbulanceGameViewer
from ui_elements.ambulance_scene.machine_menu import AmbulanceMachineMenu
from os.path import join
from gameplay.enums import ActionCost

class AmbulanceScene:
    def __init__(self, root, data_fp, data_parser, scorekeeper, log=None, suggest=None):
        self.root = root
        self.data_fp = data_fp
        self.data_parser = data_parser
        self.scorekeeper = scorekeeper
        self.log = log
        self.suggest = suggest
        self.widgets = []
        self.humanoid = self.data_parser.get_random(0) # <---
        
        user_buttons = [
            ("Skip", lambda: [self.scorekeeper.log_button_press("Skip", "ambulance"), self.scorekeeper.ambulance_skip(self.humanoid), self.update_ui(), self.get_next()]),
            ("Squish", lambda: [self.scorekeeper.log_button_press("Squish", "ambulance"), self.scorekeeper.ambulance_squish(self.humanoid), self.update_ui(), self.get_next()]),
            ("Save", lambda: [self.scorekeeper.log_button_press("Save", "ambulance"), self.scorekeeper.ambulance_save(self.humanoid), self.update_ui(), self.get_next()]),
            ("Scram", lambda: [self.scorekeeper.log_button_press("Scram", "ambulance"), self.scorekeeper.ambulance_scram(self.humanoid), self.update_ui(), self.capacity_meter.update_fill(0)])
        ]
        self.button_menu = AmbulanceButtonMenu(root, user_buttons)
        self.capacity_meter = AmbulanceCapacityMeter(root, 1280, 800, 10)
        self.game_viewer = AmbulanceGameViewer(root, 1280, 800, self.data_fp, self.humanoid)
        self.machine_menu = AmbulanceMachineMenu(root, [
            ("Suggest", lambda: print("Suggest")),
            ("Act", lambda: print("Act"))
        ])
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
        self.capacity_meter.update_fill(self.scorekeeper.get_current_capacity(0))

    def get_next(self):
        remaining = len(self.data_parser.unvisited[0]) # <---
        if remaining == 0 or self.scorekeeper.remaining_time <= 0:
            pass
        else:
            humanoid = self.data_parser.get_random(0) # <---
            self.humanoid = humanoid
            fp = join(self.data_fp, "ambulance_" + self.humanoid.fp)
            self.game_viewer.create_photo(fp)
        self.disable_buttons()
    
    def disable_buttons(self):
        remaining = len(self.data_parser.unvisited[0]) #<----__
        self.button_menu.disable_buttons(self.scorekeeper.remaining_time, remaining, self.scorekeeper.at_capacity(0))

    def end_day(self):
        if self.log:
            self.scorekeeper.save_log()
        self.capacity_meter.update_fill(0)
        self.game_viewer.delete_photo(None)
        # ambulance_scram() is now handled by scorekeeper.end_day()
        # No summary transition here; UI handles it via scorekeeper


    def destroy(self):
        for widget in self.widgets:
            widget.destroy()
