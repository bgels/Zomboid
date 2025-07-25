from ui_elements.forager_scene.button_menu import ForagerButtonMenu
from ui_elements.forager_scene.capacity_meter import ForagerCapacityMeter
from ui_elements.forager_scene.game_viewer import ForagerGameViewer
from ui_elements.forager_scene.machine_menu import ForagerMachineMenu

class ForagerScene:
    def __init__(self, root, data_fp, data_parser, scorekeeper, clock, log=None):
        self.root = root
        self.data_fp = data_fp
        self.data_parser = data_parser
        self.scorekeeper = scorekeeper
        self.log = log
        self.widgets = []
        self.plants = self.data_parser.get_random(1) # <---
        self.clock = clock
        self.button_menu = ForagerButtonMenu(
                                    root,
                                    [("Forage", lambda: print("Forage")), 
                                    ("Eat", lambda: print("Eat")), 
                                    ("Rest", lambda: print("Rest")), 
                                    ("Return", lambda: print("Return"))]
                                            )
        self.capacity_meter = ForagerCapacityMeter(root, 1280, 800, 75)
        self.game_viewer = ForagerGameViewer(root, 1280, 800, None, None)
        self.machine_menu = ForagerMachineMenu(root, [("Search", lambda: print("Search")), ("Camp", lambda: print("Camp"))])
        self.widgets.extend([
            self.button_menu.canvas,
            self.capacity_meter.canvas,
            self.game_viewer.canvas,
            self.machine_menu.canvas
        ])
        self.clock = clock #for later use, buttons don't do anything yet so don't need to update time
        
    def update_ui(self):
        self.capacity_meter.update_fill(self.scorekeeper.get_current_capacity(1))

    def get_next(self):
        remaining = len(self.data_parser.unvisited[1]) # <---
        if remaining == 0 or self.scorekeeper.remaining_time <= 0:
            pass
        else:
            plants = self.data_parser.get_random(1) # <---
            self.plants = plants
            fp = join(self.data_fp, self.plants.fp)
            self.game_viewer.create_photo(fp)
        self.disable_buttons()

    def destroy(self):
        for widget in self.widgets:
            widget.destroy()
