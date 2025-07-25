import tkinter as tk
from datetime import datetime, timedelta
from gameplay.enums import Scene
import gameplay.ambulance_scene

class Clock:
    def __init__(self, root, width, height, current_scene, scorekeeper):
        self.root = root
        self.width = width
        self.height = height

        self.start_time = datetime.strptime("07:00", "%H:%M")
        self.end_time   = datetime.strptime("21:00", "%H:%M")
        self.current_time = self.start_time
        self.day_over     = False
        self.current_scene = current_scene
        self.scorekeeper   = scorekeeper
        self.tick_amount   = 30  # how many in‑game minutes per real second

        self.label = tk.Label(
            root,
            text=self.format_time(self.current_time),
            font=("Courier", 24),
            fg="red",
            relief="flat",
            bd=0,
            highlightthickness=0
        )
        self.label.place(x=950, y=20, width=200, height=40)

        self.tick()

    def format_time(self, dt):
        return dt.strftime("%I:%M %p").lstrip("0")

    # the normal ticking of time (1 real second = tick_amount game minutes)
    def tick(self):
        if self.current_time < self.end_time - timedelta(minutes=self.tick_amount):
            self.current_time += timedelta(minutes=self.tick_amount)
            self.label.config(text=self.format_time(self.current_time))
            self.root.after(1000, self.tick)
        else:
            self.current_time = self.end_time
            self.label.config(text=self.format_time(self.current_time))
            self.day_over = True

        # update time in scorekeeper
        self.scorekeeper.update_remaining_time(self.get_time_left())

        # disable buttons / end day if on ambulance scene
        if isinstance(self.current_scene, gameplay.ambulance_scene.AmbulanceScene):
            self.current_scene.disable_buttons()
            if self.day_over:
                self.current_scene.end_day()
                print(self.scorekeeper.camp["population"])

    # manual time advance (not currently used)
    def update_time(self, minutes):
        if self.current_time < self.end_time - timedelta(minutes=minutes):
            self.current_time += timedelta(minutes=minutes)
            self.label.config(text=self.format_time(self.current_time))
        else:
            self.current_time = self.end_time
            self.label.config(text=self.format_time(self.current_time))
            self.day_over = True

        self.scorekeeper.update_remaining_time(self.get_time_left())

        if isinstance(self.current_scene, gameplay.ambulance_scene.AmbulanceScene):
            self.current_scene.disable_buttons()
            if self.day_over:
                self.current_scene.end_day()

    # returns minutes left until end_time
    def get_time_left(self):
        delta = self.end_time - self.current_time
        return int(delta.total_seconds() // 60)

    # convert a timedelta to total minutes
    def convert(self, td):
        return int(td.total_seconds() // 60)

    # switch which scene is active
    def update_scene(self, scene):
        self.current_scene = scene
        print(self.current_scene)


if __name__ == '__main__':
    root = tk.Tk()
    screen_width  = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    root.geometry(f"{screen_width}x{screen_height}")
    root.configure(bg='black')
    root.title("Digital Clock")

    # NOTE: you’ll need to pass actual current_scene and scorekeeper here
    clock = Clock(root, screen_width, screen_height, None, None)

    root.mainloop()
