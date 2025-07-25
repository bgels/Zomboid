from gameplay.enums import ActionCost, ActionState, Profession
import pandas as pd
import datetime
import json
import os



MAP_ACTION_STR_TO_INT = {s.value:i for i,s in enumerate(ActionState)}
MAP_ACTION_INT_TO_STR = [s.value for s in ActionState]


# NOTES
# 1. End day calculations for stat + resource changes are not done, supply running + forager calculation is kinda both together for now
# 2. Don't exactly know what to do with ambulance assignment, perhaps just morale? or maybe some other new resource; generating a list to autoamtically put into your camp roster is also an option
# 3. new references to UI now, because UI is now instanced (after each day UI is reset and constructed again after summary scene). Scorekeeper is then assigned to the new UI

# NOTES, PLEASE CAUTION!! + READ
# 1. Ambulance saving currently doesnt allow zombies to be brought back into the camp roster, we can easily change this
# Ideally we allow zombies to be saved as humanoids to be added to camp roster (so soliders can do a role) / Or we can just fail that ambulance scram if there are zombies in the ambulance if we want to go that route.

# 2. stats and resources of the camp is calculated at the end of every day. look for end_day() function at the bottom for every calculation

# 3. Foraging currently affects both supplies and food because supply running not implemented yet, should be changed when supply running is implemented

# 4. Balance changes should be made to balance how camp ppl affect food/supplies/population/morale, tweak the numbers in #configuration section below
# Food consumption is based on population stat and not # of ppl in camp roster. either buff foragers/nerf food consumption per person, or just make it based on camp roster size

# 5. The competency stats of the humanoids are not used in the current implementation, but they can be used to affect the foraging/supply running/ambulance actions in the future

# 6. readded action cost value to the ambulance actions, were they removed for soem reason? I don't remember, but they were there before

# 7. Eventually need the day to affect the amoutn of resources we need

class ScoreKeeper(object):
    def __init__(self, shift_len, capacity):
        self.shift_len = int(shift_len)  # minutes
        self.ui = None  # Will be set by UI after initialization

        self.ambulance_capacity = 10 
        self.forager_capacity = 8
        self.supplyrunner_capacity = 8 
        
        self.actions = 4
        
        self.logger = []
        self.all_logs = [] # Stores logs for each run/day
        
        self.day = 1
        self.assignments = {"ambulance": None, "foraging": None}
        
        self.camp = {
            "supplies": 25,
            "food": 25,
            "morale": 50.0,  # Initialize morale to 50
            "population": [] # This will hold humans saved to camp
        }
        
        # ---- stat + resource balancing variables (check function end_day() below for actual resource calculations)
        # these need to be balacned so bad
        self.food_per_forager_healthy          = 10
        self.food_per_forager_injured          = 0
        
        self.supplies_per_forager_healthy_criminal = 4
        self.supplies_per_forager_healthy_other    = 2
        
        
        
        
        self.food_consumption_per_person       = 1.5

        self.morale_bonus_doctor   = 0.9
        self.morale_bonus_scavenger = 0.6
        self.morale_bonus_generic  = 0.2
        self.morale_penalty_per_zombie = 1.0
        
        self.reset() # Initial reset when the ScoreKeeper is created
        
    def reset(self):
        """
        Resets scorekeeper's day specific metrics on new day (ambulance, current score, remaining time, current logger).
        """

        if self.logger:
            self.all_logs.append(self.logger)
        self.logger = [] # Start a fresh log for the new day
        
        self.ambulance = {
            "zombie": 0,
            "injured": 0,
            "healthy": 0,
            "humans": []
        }

        self.forager = {
            "healthy": 0,
            "rotten": 0
        }
        self.supplyrunner = {
            "supplies": 0 # Assuming 'supplies' means medical, food, tools combined or a general unit
        }
        self.scorekeeper = { # day's final saved/killed counts (name is bad, but kept for compatibility)
            "killed": 0,
            "saved": 0,
        }
        
        # Sets time for the day
        self.remaining_time = int(self.shift_len)
        
        print("ScoreKeeper: Day statistics (ambulance, forager, supplyrunner, camp, scores, remaining time, current log) reset.")

    def set_ui(self, ui):
        """
        Sets the UI reference for scene transitions.
        """
        self.ui = ui

    
    # clock controls end of day + remaining time rn, please see clock.py for details
    def update_remaining_time(self, time):
        self.remaining_time = time
        if self.remaining_time <= 0:
            self.end_day()
            # Transition to summary scene
            if self.ui:
                self.ui.show_summary()
            else:
                print("ScoreKeeper: No UI reference for summary transition.")
    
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
    

    # ----- AMBULANCE ACTIONS -----
    def enough_time(self, action_cost):
        return self.remaining_time >= ActionCost.SCRAM.value + action_cost
    
    def ambulance_save(self, humanoid):
        self.log(humanoid, 'save')
        self.remaining_time -= ActionCost.SAVE.value
        if humanoid.is_zombie():
            self.ambulance["zombie"] += 1
            # Don't add zombies to humans list - they're separate
        elif humanoid.is_injured():
            self.ambulance["injured"] += 1
            self.ambulance["humans"].append(humanoid)
        else:
            self.ambulance["healthy"] += 1
            self.ambulance["humans"].append(humanoid)


    def ambulance_squish(self, humanoid):
        self.log(humanoid, 'squish')
        self.remaining_time -= ActionCost.SQUISH.value
        if not (humanoid.is_zombie() or humanoid.is_corpse()):
            self.scorekeeper["killed"] += 1


    def ambulance_skip(self, humanoid):
        self.log(humanoid, 'skip')
        self.remaining_time -= ActionCost.SKIP.value 
        if humanoid.is_injured():
            self.scorekeeper["killed"] += 1


    def ambulance_scram(self, humanoid=None):
        if humanoid: # having humanoids in ambulance roster is optional for scram
            self.log(humanoid, 'scram')
        self.remaining_time -= ActionCost.SCRAM.value 
        
        if self.ambulance["zombie"] > 0:
            self.scorekeeper["killed"] += self.ambulance["injured"] + self.ambulance["healthy"]
        else:
            self.scorekeeper["saved"] += self.ambulance["injured"] + self.ambulance["healthy"]
            self.camp["population"].extend(self.ambulance["humans"]) # Use extend to add list items, not list itself


        self.ambulance["zombie"] = 0
        self.ambulance["injured"] = 0
        self.ambulance["healthy"] = 0
        self.ambulance["humans"] = [] # Clear the list of actual human objects
    
    # ----- FORAGER ACTIONS -----

    # Placeholder for forager actions (if 'main' introduced them later)
    def forager_action(self, action_type, items):
        """Example: logs foraging action and updates supplies/food."""
        # You'll need to implement actual forager logic here
        # For now, just a placeholder to show where it would go
        print(f"Forager: {action_type} for {items}")
        # self.remaining_time -= ActionCost.FORAGE.value # Assuming a FORAGE action cost
        # self.camp['food'] += items.get('food', 0)
        # self.forager['healthy'] += items.get('healthy', 0)
    
    
    # ----- SUPPLY RUNNER ACTIONS -----
    
    # Placeholder for supplyrunner actions
    def supplyrunner_action(self, action_type, items):
        """Example: logs supply running action and updates supplies."""
        # You'll need to implement actual supply runner logic here
        # For now, just a placeholder
        print(f"SupplyRunner: {action_type} for {items}")
        # self.remaining_time -= ActionCost.SUPPLYRUN.value # Assuming a SUPPLYRUN action cost
        # self.camp['supplies'] += items.get('medical', 0) + items.get('tools', 0)
    
    
    # =====================  END‑OF‑DAY  ======================================
    def end_day(self):
        """
        Flush ambulance, apply resource production / morale / food use,
        reset time & increment day.
        """
        
        ambulance_worker = self.assignments["ambulance"]
        forager = self.assignments["foraging"]
        
        # forager job calculation first
        if forager:
            if forager.is_injured():
                food_gain = self.food_per_forager_injured
                supplies_gain = 0
            else:
                food_gain = self.food_per_forager_healthy
                supplies_gain = (self.supplies_per_forager_healthy_criminal
                                 if forager.profession == Profession.CRIMINAL
                                 else self.supplies_per_forager_healthy_other)
            self.camp["food"]     += food_gain
            self.camp["supplies"] += supplies_gain
        
        # supply runner calculation second
        


        # morale
        morale_delta = 0.0
        
        # role bonus morale
        if ambulance_worker and ambulance_worker.profession == Profession.DOCTOR and ambulance_worker.is_healthy():
            morale_delta += self.morale_bonus_doctor
        if forager and forager.profession == Profession.SCAVENGER and forager.is_healthy():
            morale_delta += self.morale_bonus_scavenger
        # generic morale
        if ambulance_worker and ambulance_worker.is_healthy() and ambulance_worker.profession != Profession.DOCTOR:
            morale_delta += self.morale_bonus_generic
        if forager and forager.is_healthy() and forager.profession != Profession.CRIMINAL:
            morale_delta += self.morale_bonus_generic

        # zombie penalty
        zombies = self.ambulance["zombie"]
        morale_delta -= zombies * self.morale_penalty_per_zombie
        self.camp["morale"] = max(0.0, min(100.0, self.camp["morale"] + morale_delta))

        # food
        total_people = len(self.camp["population"])
        consumption = int(total_people * self.food_consumption_per_person)
        self.camp["food"] = max(0, self.camp["food"] - consumption)


        self.ambulance_scram()

        # Save daily stats to local file
        self._save_daily_stats_to_local_file()
        self.day += 1
        print(f"End of day {self.day-1}: morale={self.camp['morale']:.1f}, food={self.camp['food']}, supplies={self.camp['supplies']}")

    # ------------------------------------------------------------------------
    
    # Other methods for ScoreKeeper
    # Might seem redundant, but calling scorekeeper.scorekeeper is weird, so this is the main method to get the # of killed/saved
    def get_score(self):
        """
        Returns the final score for the day after processing ambulance contents.
        Note: This method calls ambulance_scram() internally, which modifies the scorekeeper's
        'saved' and 'killed' counts and empties the ambulance.
        """
        self.ambulance_scram() # Process remaining ambulance contents before returning the final score
        return self.scorekeeper

    def _save_daily_stats_to_local_file(self):
        """
        Saves the current day's statistics to the local game_history.json file.
        It reads existing data, appends the new data, and then writes the complete list.
        """
        try:
            # Path for the local history JSON file
            history_file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'game_history.json')
            
            # Use scorekeeper data directly since ambulance_scram has already been called
            final_scores = self.scorekeeper  # this returns a dict with 'saved' and 'killed'
            camp_snapshot = self.camp

            timestamp_str = datetime.datetime.now().isoformat()
            
            daily_stats_data = {
                "timestamp": timestamp_str,
                "dayNumber": self.day - 1,  # Use day - 1 since we increment day at end of end_day
                "saved": final_scores.get("saved", 0),
                "killed": final_scores.get("killed", 0),
                "medical_supplies": camp_snapshot.get("supplies", 0),
                "food_supplies": camp_snapshot.get("food", 0),
                "tool_supplies": 0, # Assuming 'tools' might be a separate key or part of 'supplies'
                                    # If not explicit, keep at 0 or derive if possible
                "gameMode": "user",
            }

            historical_data = []
            if os.path.exists(history_file_path):
                with open(history_file_path, 'r') as f:
                    try:
                        existing_data = json.load(f)
                        if isinstance(existing_data, list):
                            historical_data = existing_data
                        else:
                            print(f"Warning: History file '{history_file_path}' contains invalid format (not a list). Starting new history.")
                    except json.JSONDecodeError:
                        print(f"Warning: History file '{history_file_path}' is empty or malformed. Starting new history.")
            
            historical_data.append(daily_stats_data)

            with open(history_file_path, 'w') as f:
                json.dump(historical_data, f, indent=4)
            
            print(f"Local Storage: Daily stats for Day {self.day - 1} saved successfully to {history_file_path}")

        except Exception as e:
            print(f"Local Storage Error: Failed to save daily stats: {e}")







    # functions below most likely for AI training purposes, not used in gameplay
    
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


    def get_current_capacity(self, class_type: int):
        # class_type is unused here since this method is specific to ambulance.
        # If you later have get_current_capacity for other types, you'd add similar methods.
        return self.ambulance["zombie"] + self.ambulance["injured"] + self.ambulance["healthy"]

    def at_capacity(self, class_type: int):
        # class_type is unused here since this method is specific to ambulance.
        return self.ambulance["zombie"] + self.ambulance["injured"] + self.ambulance["healthy"] >= self.ambulance_capacity

    
    @staticmethod
    def get_action_idx(class_string):
        return MAP_ACTION_STR_TO_INT[class_string]
    
    @staticmethod
    def get_action_string(class_idx):
        return MAP_ACTION_INT_TO_STR[class_idx]
    
    @staticmethod
    def get_all_actions():
        return MAP_ACTION_INT_TO_STR

    # ------------------ END OF DAY SYSTEM ------------------
    def end_day(self):
        """
        Process end of day: flush ambulance, produce resources, update population/morale,
        consume food, reset time and assignments.
        """
        
        # foraging production, competency stat should be added as a factor here? maybe?
        forager = self.assignments["foraging"]
        if forager:
            if forager.is_injured():
                food_gain = self.food_per_forager_injured
                supplies_gain = 0
            else:
                food_gain = self.food_per_forager_healthy
                if forager.profession == Profession.CRIMINAL:
                    supplies_gain = self.supplies_per_forager_healthy_criminal
                else:
                    supplies_gain = self.supplies_per_forager_healthy_other
            self.camp["food"] += food_gain
            self.camp["supplies"] += supplies_gain
        
        # population stat (NOT CAMP ROSTER) change (doctors + healthy non‑doctors minus zombies)
        doctors = sum(1 for h in self.camp_survivors if h.profession == Profession.DOCTOR)
        healthy_non_doctors = sum(1 for h in self.camp_survivors if h.profession != Profession.DOCTOR and h.is_healthy())
        zombies = sum(1 for h in self.camp_survivors if h.is_zombie())
        
        pop_delta = doctors * self.population_gain_per_doctor + healthy_non_doctors * self.population_gain_per_healthy_non_doctor - zombies * self.population_loss_per_zombie
        self.camp["population"] += pop_delta
        
        
        # morale (assignments bonuses)
        morale_delta = 0.0
        ambulance_worker = self.assignments["ambulance"]
        
        # Extra morale for occupying jobs with the right professions
        if ambulance_worker and ambulance_worker.profession == Profession.DOCTOR and ambulance_worker.is_healthy():
            morale_delta += self.morale_bonus_doctor
        if forager and forager.profession == Profession.CIVILIAN and forager.is_healthy():
            morale_delta += self.morale_bonus_civilian
        
        # generic morale for just occupying jobs
        if ambulance_worker and ambulance_worker.is_healthy() and ambulance_worker.profession not in (Profession.DOCTOR):
            morale_delta += self.morale_bonus_generic
        if forager and forager.is_healthy() and forager.profession not in (Profession.CRIMINAL):
            morale_delta += self.morale_bonus_generic
        
        # zombie penalty
        morale_delta -= zombies * self.morale_penalty_per_zombie
        self.camp["morale"] = max(0.0, min(100.0, self.camp["morale"] + morale_delta))
        
        # food consumption, using population rn and not camp roster
        total_people = self.camp["population"]
        consumption = int(total_people * self.food_consumption_per_person)
        self.camp["food"] = max(0, self.camp["food"] - consumption)
        
        # flush ambulance at tge end (if there are any humans left in the ambulance after time runs out, they will be added to the camp roster, not accounted for until the next day)
        self.ambulance_scram()
        
        
        self.remaining_time = self.shift_len
        self.day += 1

    def camp_kick(self, humanoid):
        """Remove a humanoid from camp_survivors (exile them)"""
        if humanoid in self.camp_survivors:
            self.camp_survivors.remove(humanoid)
            self.camp["population"] -= 1 # UNSAFE PROBABLY LOL PLEASE CHANGE
            print(f"[KICK] {humanoid.fp} removed from camp")
            
            # Remove from assignments if they were assigned
            if self.assignments["ambulance"] == humanoid:
                self.assignments["ambulance"] = None
            if self.assignments["foraging"] == humanoid:
                self.assignments["foraging"] = None

    def camp_kill(self, humanoid):
        """Kill a humanoid (remove from camp and update killed count)"""
        if humanoid in self.camp_survivors:
            self.camp_survivors.remove(humanoid)
            self.camp["population"] -= 1 # UNSAFE PROBABLY LOL PLEASE CHANGE
            self.scorekeeper["killed"] += 1
            print(f"[KILL] {humanoid.fp} killed")
            
            # Remove from assignments if they were assigned
            if self.assignments["ambulance"] == humanoid:
                self.assignments["ambulance"] = None
            if self.assignments["foraging"] == humanoid:
                self.assignments["foraging"] = None
