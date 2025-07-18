import tkinter as tk
from datetime import datetime, timedelta

class Clock:
    def __init__(self, root, width, height, current_scene, scorekeeper):
        self.root = root
        self.width = width
        self.height = height

        self.start_time = datetime.strptime("07:00", "%H:%M")
        self.end_time = datetime.strptime("21:00", "%H:%M")
        self.current_time = self.start_time
        self.day_over = False
        self.current_scene = current_scene
        self.scorekeeper = scorekeeper

        self.label = tk.Label(
            root,
            text=self.format_time(self.current_time),
            font=("Courier", 48),
            bg="black",
            fg="red"
        )
        self.label.place(relx=1.0, rely=1.0, anchor="se", x=-20, y=-20)  # bottom right with padding

        self.tick()

    def format_time(self, dt):
        return dt.strftime("%I:%M %p").lstrip("0")

    #the normal ticking of time. 1 second = 20 minutes in game, 7am-9pm.
    def tick(self):
        if self.current_time < self.end_time - timedelta(minutes = 20):
            self.current_time += timedelta(minutes=20)
            self.label.config(text = self.format_time(self.current_time))
            self.root.after(1000, self.tick)  # 1 second = 20 minutes
        else:
            self.label.config(text = self.format_time(datetime.strptime("21:00", "%H:%M")))
            self.day_over = True

        #update time in scorekeeper too
        self.scorekeeper.update_remaining_time(self.get_time_left())

        #check if buttons need to be disabled
        if(type(self.current_scene) == 'ambulance_scene'):
            self.current_scene.disable_buttons()

    #manually update time, usually from button presses. updates scorekeeper time too
    def update_time(self, time):
        """Advance time manually by 20 minutes."""
        if self.current_time < self.end_time - timedelta(minutes = time):
            self.current_time += timedelta(minutes=time)
            self.label.config(text=self.format_time(self.current_time))
        else:
            self.label.config(text = self.format_time(datetime.strptime("21:00", "%H:%M")))
            self.day_over = True

        #update time in scorekeeper
        self.scorekeeper.update_remaining_time(self.get_time_left())

        #check if buttons need to be disabled
        if(type(self.current_scene) == 'ambulance_scene'):
            self.current_scene.disable_buttons()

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
