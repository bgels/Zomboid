from ui_elements.forager_scene.button_menu import ForagerButtonMenu
from ui_elements.forager_scene.capacity_meter import ForagerCapacityMeter
from ui_elements.forager_scene.game_viewer import ForagerGameViewer
from ui_elements.forager_scene.machine_menu import ForagerMachineMenu

class ForagerScene:
    def __init__(self, root, clock):
        self.root = root
        self.widgets = []
        self.button_menu = ForagerButtonMenu(
                                    root,
                                    [("Forage", lambda: print("Forage")), 
                                    ("Eat", lambda: print("Eat")), 
                                    ("Rest", lambda: print("Rest")), 
                                    ("Return", lambda: print("Return"))]
                                            )
        self.capacity_meter = ForagerCapacityMeter(root, 1280, 800, 8)
        self.game_viewer = ForagerGameViewer(root, 1280, 800, None, None)
        self.machine_menu = ForagerMachineMenu(root, [("Search", lambda: print("Search")), ("Camp", lambda: print("Camp"))])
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
