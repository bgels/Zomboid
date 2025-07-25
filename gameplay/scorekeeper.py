from gameplay.enums import ActionCost, ActionState
import pandas as pd


MAP_ACTION_STR_TO_INT = {s.value:i for i,s in enumerate(ActionState)}
MAP_ACTION_INT_TO_STR = [s.value for s in ActionState]

class ScoreKeeper(object):
    def __init__(self, shift_len, capacity):
        self.shift_len = int(shift_len)  # minutes
        # Retain specific capacities from 'main'
        self.ambulance_capacity = 10 # Main had 10
        self.forager_capacity = 75   # Main had 8
        self.supplyrunner_capacity = 8 # Main had 8
        # Use the 'capacity' argument for general purpose or as initial ambulance_capacity
        # For now, keeping main's specific capacities.
        
        self.actions = 4
        
        self.logger = []
        self.all_logs = [] # Stores logs for each run/day

        self.reset() # Initial reset when the ScoreKeeper is created
        
    def reset(self):
        """
        Resets scorekeeper's day-specific metrics (ambulance, current score, remaining time, current logger).
        This effectively prepares the ScoreKeeper for a new game day.
        """
        # Append the current day's log to all_logs before clearing the logger for the new day
        # Only append if there was any activity in the logger for the past day
        if self.logger:
            self.all_logs.append(self.logger)
        self.logger = [] # Start a fresh log for the new day
        
        self.ambulance = {
            "zombie": 0,
            "injured": 0,
            "healthy": 0,
            "humans": [] # Keep this from 'main' branch
        }
        # Keep new dictionaries from 'main'
        self.forager = {
            "healthy": 0,
            "unhealthy": 0
        }
        self.supplyrunner = {
            "supplies": 0 # Assuming 'supplies' means medical, food, tools combined or a general unit
        }
        self.scorekeeper = { # This holds the day's final saved/killed counts
            "killed": 0,
            "saved": 0,
        }
        # Keep 'camp' from 'main'
        self.camp = {
            "supplies": 25, # Initial camp supplies (medical, food, tools) - assuming these are what you want to plot for daily supplies
            "food": 25,
            "population": [] # This will hold humans saved to camp
        }
        
        # Reset remaining time based on shift_len (from HEAD)
        self.remaining_time = int(self.shift_len)
        
        print("ScoreKeeper: Day statistics (ambulance, forager, supplyrunner, camp, scores, remaining time, current log) reset.")

    # From HEAD: Public method called by the UI to reset the ScoreKeeper for a new game day.
    def reset_day(self):
        """
        Public method called by the UI to reset the ScoreKeeper for a new game day.
        It delegates to the internal 'reset' method.
        """
        self.reset()
        
    # From MAIN: updates remaining time (e.g., from UI clock)
    def update_remaining_time(self, time):
        self.remaining_time = time
    
    def log(self, humanoid, action):
        """
        Logs current action taken against a humanoid.
        """
        # Ensure 'capacity' argument for log reflects current context (e.g., ambulance, forager)
        # For now, it assumes ambulance context based on main's original line.
        current_capacity_info = 0
        if isinstance(humanoid, dict) and 'class_type' in humanoid: # If humanoid is a dict from multi-class system
             # This is a placeholder; you'd need logic to determine which capacity to report
             current_capacity_info = self.get_current_capacity(0) # Assuming this is the relevant capacity for the log
        else: # Original humanoid object
            current_capacity_info = self.get_current_capacity(0) # Default to ambulance capacity
        
        self.logger.append({"humanoid_class":humanoid.state if hasattr(humanoid, 'state') else 'N/A',
                            "humanoid_fp":humanoid.fp if hasattr(humanoid, 'fp') else 'N/A',
                            "action":action,
                            "remaining_time":self.remaining_time,
                            "capacity":current_capacity_info, # Using a unified capacity check
                            })
        
    def save_log(self):
        """
        Saves a single log.csv file containing the actions that were taken,
        and the humanoids presented at the time. Note: will overwrite previous logs.
        """
        # Ensure the last day's log is also included before saving
        if self.logger and (not self.all_logs or self.logger != self.all_logs[-1]): # Avoid adding duplicate if already added by reset
             self.all_logs.append(self.logger)

        logs = []
        for i, log_data in enumerate(self.all_logs): # Renamed 'log' to 'log_data' to avoid conflict with method name
            log_df = pd.DataFrame(log_data)
            log_df['local_run_id'] = i
            logs.append(log_df)
        
        if logs: # Only concatenate if there are logs to combine
            logs_df_combined = pd.concat(logs, ignore_index=True)
            logs_df_combined.to_csv('log.csv', index=False) # prevents writing DataFrame index
            print("Logs saved to log.csv")
        else:
            print("No logs to save.")
        
    def enough_time(self, action_cost):
        return self.remaining_time >= ActionCost.SCRAM.value + action_cost

    # Renamed from 'save' to 'ambulance_save' (from main) and kept time decrement (from HEAD)
    def ambulance_save(self, humanoid):
        self.log(humanoid, 'save')
        self.remaining_time -= ActionCost.SAVE.value # Keep time decrement from HEAD
        if humanoid.is_zombie():
            self.ambulance["zombie"] += 1
        elif humanoid.is_injured():
            self.ambulance["injured"] += 1
            self.ambulance["humans"].append(humanoid) # From 'main'
        else:
            self.ambulance["healthy"] += 1
            self.ambulance["humans"].append(humanoid) # From 'main'

    # Renamed from 'squish' to 'ambulance_squish' (from main) and kept time decrement (from HEAD)
    def ambulance_squish(self, humanoid):
        self.log(humanoid, 'squish')
        self.remaining_time -= ActionCost.SQUISH.value # Keep time decrement from HEAD
        if not (humanoid.is_zombie() or humanoid.is_corpse()):
            self.scorekeeper["killed"] += 1

    # Renamed from 'skip' to 'ambulance_skip' (from main) and kept time decrement (from HEAD)
    def ambulance_skip(self, humanoid):
        self.log(humanoid, 'skip')
        self.remaining_time -= ActionCost.SKIP.value # Keep time decrement from HEAD
        if humanoid.is_injured():
            self.scorekeeper["killed"] += 1

    # Renamed from 'scram' to 'ambulance_scram' (from main) and kept time decrement (from HEAD)
    def ambulance_scram(self, humanoid=None):
        if humanoid: # humanoid is optional for scram, if called at end of day
            self.log(humanoid, 'scram')
        self.remaining_time -= ActionCost.SCRAM.value # Keep time decrement from HEAD
        
        if self.ambulance["zombie"] > 0:
            self.scorekeeper["killed"] += self.ambulance["injured"] + self.ambulance["healthy"]
        else:
            self.scorekeeper["saved"] += self.ambulance["injured"] + self.ambulance["healthy"]
            self.camp["population"].extend(self.ambulance["humans"]) # Use extend to add list items, not list itself
            # The 'main' branch had .append(self.ambulance["humans"]) which would nest lists.
            # Using extend assumes camp["population"] will be a flat list of Humanoid objects.

        self.ambulance["zombie"] = 0
        self.ambulance["injured"] = 0
        self.ambulance["healthy"] = 0
        self.ambulance["humans"] = [] # Clear the list of actual human objects

    def forager_skip(self):
        pass

    def forager_forage(self, plants):
        self.forager["healthy"] += plants.healthy
        self.forager["unhealthy"] += plants.unhealthy


    def forager_scram(self):
        print(str(self.forager["healthy"]) + str(self.forager["unhealthy"]))
        self.camp["food"] += self.forager["healthy"] - self.forager["unhealthy"]
        if self.camp["food"] < 0:
            self.camp["food"] = 0

        print(self.camp["food"])

        self.forager["healthy"] = 0
        self.forager["unhealthy"] = 0
        


    # Placeholder for supplyrunner actions
    def supplyrunner_action(self, action_type, items):
        """Example: logs supply running action and updates supplies."""
        # You'll need to implement actual supply runner logic here
        # For now, just a placeholder
        print(f"SupplyRunner: {action_type} for {items}")
        # self.remaining_time -= ActionCost.SUPPLYRUN.value # Assuming a SUPPLYRUN action cost
        # self.camp['supplies'] += items.get('medical', 0) + items.get('tools', 0)


    def available_action_space(self):
        # This currently returns actions for the ambulance context.
        # If 'main' intends this to be dynamic based on current scene,
        # this method would need to be updated.
        action_dict = {s.value:True for s in ActionState}
        if self.remaining_time <= 0:
            action_dict['save'] = False
            action_dict['squish'] = False
            action_dict['skip'] = False
        if self.at_capacity(0): # Assume class_type 0 for ambulance
            action_dict['save'] = False
        return [action_dict[s.value] for s in ActionState]
        
    def map_do_action(self, idx, humanoid):
        # This method also assumes an ambulance context (idx 0-3 correspond to ambulance actions)
        # If 'main' intends map_do_action to be a generic dispatcher for all scenes,
        # it would need to be re-designed, possibly taking a scene_type argument.
        if idx == 0:
            if self.remaining_time <= 0 or self.at_capacity(0):
                return False
            self.ambulance_save(humanoid) # Renamed method
        elif idx == 1:
            if self.remaining_time <= 0:
                return False
            self.ambulance_squish(humanoid) # Renamed method
        elif idx == 2:
            if self.remaining_time <= 0:
                return False
            self.ambulance_skip(humanoid) # Renamed method
        elif idx == 3:
            self.ambulance_scram(humanoid) # Renamed method
        else:
            raise ValueError("action index range exceeded")
        return True
        
    def get_cumulative_reward(self):
        """
        Returns cumulative reward (current score).
        Note: The 'get_score()' method below *also* modifies the score by calling ambulance_scram().
        """
        killed = self.scorekeeper["killed"]
        saved = self.scorekeeper["saved"] 
        # Content of the ambulance also contributes to the score at the end of the day
        if self.ambulance["zombie"] > 0:
            killed += self.ambulance["injured"] + self.ambulance["healthy"]
        else:
            saved += self.ambulance["injured"] + self.ambulance["healthy"]
        return saved - killed

    # From MAIN: Specific capacity checks for ambulance
    def get_current_capacity(self, class_type: int):
        # class_type is unused here since this method is specific to ambulance.
        # If you later have get_current_capacity for other types, you'd add similar methods.
        if class_type == 0:
            return self.ambulance["zombie"] + self.ambulance["injured"] + self.ambulance["healthy"]
        if class_type == 1:
            if self.forager["healthy"] + self.forager["unhealthy"] > self.forager_capacity:
                return self.forager_capacity
            return self.forager["healthy"] + self.forager["unhealthy"]

    def at_capacity(self, class_type: int):
        # class_type is unused here since this method is specific to ambulance.
        if class_type == 0:
            return self.ambulance["zombie"] + self.ambulance["injured"] + self.ambulance["healthy"] >= self.ambulance_capacity
        if class_type == 1:
            return self.forager["healthy"] + self.forager["unhealthy"] >= self.forager_capacity

    def get_score(self):
        """
        Returns the final score for the day after processing ambulance contents.
        Note: This method calls ambulance_scram() internally, which modifies the scorekeeper's
        'saved' and 'killed' counts and empties the ambulance.
        """
        self.ambulance_scram() # Process remaining ambulance contents before returning the final score
        return self.scorekeeper
    
    @staticmethod
    def get_action_idx(class_string):
        return MAP_ACTION_STR_TO_INT[class_string]
    
    @staticmethod
    def get_action_string(class_idx):
        return MAP_ACTION_INT_TO_STR[class_idx]
    
    @staticmethod
    def get_all_actions():
        return MAP_ACTION_INT_TO_STR
