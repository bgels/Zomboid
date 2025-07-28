import tkinter as tk
from datetime import datetime, timedelta
from gameplay.enums import Scene
import gameplay.ambulance_scene

class Clock:
    def __init__(self, root, width, height, current_scene, scorekeeper, ui=None):
        self.root = root
        self.width = width
        self.height = height
        self.ui = ui  # Reference to UI for direct method calls

        self.start_time = datetime.strptime("07:00", "%H:%M")
        self.end_time = datetime.strptime("21:00", "%H:%M")
        self.current_time = self.start_time
        self.day_over = False
        self.current_scene = current_scene
        self.scorekeeper = scorekeeper
        self.tick_amount = 30 #how much time we want to tick every second (set to 60 rn to speed up testing)
        self._paused = False
        self._tick_after_id = None

        self.label = tk.Label(
            root,
            text=self.format_time(self.current_time),
            font=("Courier", 24),
            fg="red",
            relief="flat",
            bd=0,
            highlightthickness=0
        )
        self.label.place(x=1000, y=20, width=200, height=40)

        self.tick()

    def format_time(self, dt):
        return dt.strftime("%I:%M %p").lstrip("0")

    #the normal ticking of time. 1 second = 20 minutes in game, 7am-9pm.
    def tick(self):
        if self._paused:
            return
        if self.current_time < self.end_time - timedelta(minutes = self.tick_amount):
            self.current_time += timedelta(minutes=self.tick_amount)
            self.label.config(text = self.format_time(self.current_time))
            self._tick_after_id = self.root.after(1000, self.tick)  # 1 second = 30 minutes
        else:
            self.label.config(text = self.format_time(datetime.strptime("21:00", "%H:%M")))
            self.current_time = self.end_time
            if not self.day_over:  # Only trigger end-of-day once
                self.day_over = True

        #update time in scorekeeper (scorekeeper handles end-of-day transitions)
        self.scorekeeper.update_remaining_time(self.get_time_left())

        #check if buttons need to be disabled
        if type(self.current_scene) is gameplay.ambulance_scene.AmbulanceScene:
            self.current_scene.disable_buttons()
            if (self.day_over):
                self.current_scene.end_day()
                print(self.scorekeeper.camp["population"])

    #manually update time, usually from button presses. updates scorekeeper time too. CURRENTLY NOT IN USE!!!!!
    def update_time(self, time):
        #advance time manually
        if self.current_time < self.end_time - timedelta(minutes = time):
            self.current_time += timedelta(minutes=time)
            self.label.config(text=self.format_time(self.current_time))
        else:
            self.label.config(text = self.format_time(datetime.strptime("21:00", "%H:%M")))
            self.current_time = self.end_time
            self.day_over = True

        #update time in scorekeeper
        self.scorekeeper.update_remaining_time(self.get_time_left())

        #check if buttons need to be disabled
        if type(self.current_scene) is gameplay.ambulance_scene.AmbulanceScene:
            self.current_scene.disable_buttons()
            if (self.day_over):
                self.current_scene.end_day()

    #check if an action has enough time left, probably gonna use this to disable buttons and stuff
    def get_time_left(self):
        delta = self.end_time - self.current_time
        return int(delta.total_seconds() // 60)  # minutes left
    
    #convert datetime to int in minutes
    def convert(self, time):
        return int(time.total_seconds() // 60)
    
    #update which scene is currently on, used to disable correct buttons
    def update_scene(self, scene):
        self.current_scene = scene
        print(self.current_scene)

    def reset_day(self):
        """
        Resets the clock for a new day.
        """
        self.current_time = self.start_time
        self.day_over = False
        self.label.config(text=self.format_time(self.current_time))
        print("Clock: Reset for new day.")
        # Restart the tick since we're starting a new day
        self.root.after(1000, self.tick)

    def pause(self):
        self._paused = True
        if self._tick_after_id is not None:
            self.root.after_cancel(self._tick_after_id)
            self._tick_after_id = None
    def resume(self):
        if not self._paused:
            return
        self._paused = False
        if self.current_time < self.end_time:
            self.tick()


if __name__ == '__main__':
    root = tk.Tk()
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    root.geometry(f"{screen_width}x{screen_height}")
    root.configure(bg='black')
    root.title("Digital Clock")

    clock = Clock(root, screen_width, screen_height)

    root.mainloop()


# # Main Function Trigger
# if __name__ == '__main__':
#     root = Clock()
#
#     # Creating Main Loop
#     while True:
#         root.update()
#         root.update_idletasks()
#         root.update_class(12, 15)
