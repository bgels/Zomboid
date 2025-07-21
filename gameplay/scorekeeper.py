from gameplay.enums import ActionCost, ActionState
import pandas as pd

MAP_ACTION_STR_TO_INT = {s.value:i for i,s in enumerate(ActionState)}
MAP_ACTION_INT_TO_STR = [s.value for s in ActionState]

class ScoreKeeper(object):
    def __init__(self, shift_len, capacity):
        self.shift_len = int(shift_len)  # minutes
        self.capacity = capacity
        
        self.actions = 4
        
        self.logger = []
        self.all_logs = [] # Stores logs for each run/day

        self.reset() #  reset when the ScoreKeeper is created
        
    def reset(self):
        """
        Resets scorekeeper's day-specific metrics (ambulance, current score, remaining time, current logger).
        This effectively prepares the ScoreKeeper for a new game day.
        """
        # Append the current day's log to all_logs before clearing the logger for the new day. Only append if there was any activity in the logger for the past day
        if self.logger:
            self.all_logs.append(self.logger)
        self.logger = [] # Start a fresh log for the new day
        
        self.ambulance = {
            "zombie": 0,
            "injured": 0,
            "healthy": 0
        }
        self.scorekeeper = { # This holds the day's final saved/killed counts
            "killed": 0,
            "saved": 0,
        }
        self.remaining_time = int(self.shift_len) # Reset remaining time for the new day
        print("ScoreKeeper: Day statistics (ambulance, scores, remaining time, current log) reset.")

    # UI Integration
    def reset_day(self):
        """
        Public method called by the UI to reset the ScoreKeeper for a new game day.
        It delegates to the internal 'reset' method.
        """
        self.reset()
        
    def log(self, humanoid, action):
        """
        Logs current action taken against a humanoid.
        """
        self.logger.append({"humanoid_class":humanoid.state,
                            "humanoid_fp":humanoid.fp,
                            "action":action,
                            "remaining_time":self.remaining_time,
                            "capacity":self.get_current_capacity(),
                            })
        
    def save_log(self):
        """
        Saves a single log.csv file containing the actions that were taken,
        and the humanoids presented at the time. Note: will overwrite previous logs.
        """
        # Ensure the last day's log is also included before saving
        if self.logger and self.logger != self.all_logs[-1]: # Avoid adding duplicate
             self.all_logs.append(self.logger)

        logs = []
        for i, log in enumerate(self.all_logs):
            log_df = pd.DataFrame(log)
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

    def save(self, humanoid):
        self.log(humanoid, 'save')
        self.remaining_time -= ActionCost.SAVE.value
        if humanoid.is_zombie():
            self.ambulance["zombie"] += 1
        elif humanoid.is_injured():
            self.ambulance["injured"] += 1
        else:
            self.ambulance["healthy"] += 1

    def squish(self, humanoid):
        self.log(humanoid, 'squish')
        self.remaining_time -= ActionCost.SQUISH.value
        if not (humanoid.is_zombie() or humanoid.is_corpse()):
            self.scorekeeper["killed"] += 1

    def skip(self, humanoid):
        self.log(humanoid, 'skip')
        self.remaining_time -= ActionCost.SKIP.value
        if humanoid.is_injured():
            self.scorekeeper["killed"] += 1

    def scram(self, humanoid=None):
        if humanoid: # humanoid is optional for scram, if called at end of day
            self.log(humanoid, 'scram')
        
        self.remaining_time -= ActionCost.SCRAM.value
        if self.ambulance["zombie"] > 0:
            self.scorekeeper["killed"] += self.ambulance["injured"] + self.ambulance["healthy"]
        else:
            self.scorekeeper["saved"] += self.ambulance["injured"] + self.ambulance["healthy"]

        self.ambulance["zombie"] = 0
        self.ambulance["injured"] = 0
        self.ambulance["healthy"] = 0
    
    def available_action_space(self):
        action_dict = {s.value:True for s in ActionState}
        if self.remaining_time <= 0:
            action_dict['save'] = False
            action_dict['squish'] = False
            action_dict['skip'] = False
        if self.at_capacity():
            action_dict['save'] = False
        return [action_dict[s.value] for s in ActionState]
        
    def map_do_action(self, idx, humanoid):
        if idx == 0:
            if self.remaining_time <= 0 or self.at_capacity():
                return False
            self.save(humanoid)
        elif idx == 1:
            if self.remaining_time <= 0:
                return False
            self.squish(humanoid)
        elif idx == 2:
            if self.remaining_time <= 0:
                return False
            self.skip(humanoid)
        elif idx == 3:
            self.scram(humanoid)
        else:
            raise ValueError("action index range exceeded")
        return True
        
    def get_cumulative_reward(self):
        """
        Returns cumulative reward (current score).
        Note: The 'get_score()' method below *also* modifies the score by calling scram().
        Consider which method you want the SummaryScene to use for displaying the final score.
        If this is just an ongoing "reward" throughout the day, it might not need to call scram.
        """
        killed = self.scorekeeper["killed"]
        saved = self.scorekeeper["saved"] 
        #  content of the ambulance also contributes to the score at the end of the day
        if self.ambulance["zombie"] > 0:
            killed += self.ambulance["injured"] + self.ambulance["healthy"]
        else:
            saved += self.ambulance["injured"] + self.ambulance["healthy"]
        return saved - killed

    def get_current_capacity(self):
        return sum(self.ambulance.values())

    def at_capacity(self):
        return sum(self.ambulance.values()) >= self.capacity

    def get_score(self):
        """
        Returns the final score for the day after processing ambulance contents.
        Note: This method calls scram() internally, which modifies the scorekeeper's
        'saved' and 'killed' counts and empties the ambulance.
        If SummaryScene calls this, it processes the final score.
        """
        self.scram() # Process remaining ambulance contents before returning the final score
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