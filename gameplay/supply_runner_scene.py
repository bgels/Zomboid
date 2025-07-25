from ui_elements.supply_runner_scene.button_menu import SupplyRunnerButtonMenu
from ui_elements.supply_runner_scene.capacity_meter import SupplyRunnerCapacityMeter
from ui_elements.supply_runner_scene.game_viewer import SupplyRunnerGameViewer
from ui_elements.supply_runner_scene.machine_menu import SupplyRunnerMachineMenu

class SupplyRunnerScene:
    def __init__(self, root, clock):
        self.root = root
        self.widgets = []
        self.button_menu = SupplyRunnerButtonMenu(
                                    root,
                                    [("Skip", lambda: print("Skip")), 
                                    ("Search", lambda: print("Search")), 
                                    ("Clear Zombies", lambda: print("Clear Zombies")), 
                                    ("Return", lambda: print("Return"))]
                                            )
        self.capacity_meter = SupplyRunnerCapacityMeter(root, 1280, 800, 8)
        self.game_viewer = SupplyRunnerGameViewer(root, 1280, 800, None, None)
        self.machine_menu = SupplyRunnerMachineMenu(root, [("Search", lambda: print("Search")), ("Camp", lambda: print("Camp"))])
        self.widgets.extend([
            self.button_menu.canvas,
            self.capacity_meter.canvas,
            self.game_viewer.canvas,
            self.machine_menu.canvas
        ])
        self.clock = clock #for later use, buttons don't do anything yet so don't need to update time
        
    def destroy(self):
        for widget in self.widgets:
            widget.destroy()
