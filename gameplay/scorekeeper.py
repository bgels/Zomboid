from gameplay.enums import ActionCost, ActionState, Profession
import pandas as pd


MAP_ACTION_STR_TO_INT = {s.value:i for i,s in enumerate(ActionState)}
MAP_ACTION_INT_TO_STR = [s.value for s in ActionState]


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
        self.ambulance_capacity = 10
        self.forager_capacity = 8
        self.supplyrunner_capacity = 8
        
        self.actions = 4
        
        self.logger = []
        self.all_logs = []
        
        # assignments (one humanoid each)
        self.assignments = {"ambulance": None, "foraging": None}
        
        # roster + day/time
        self.camp_survivors = []
        self.day = 1
        
        # configuration (tunable)
        self.food_per_forager_healthy = 10
        self.food_per_forager_injured = 0
        self.supplies_per_forager_healthy_criminal = 4
        self.supplies_per_forager_healthy_other = 2
        self.food_consumption_per_person = 1.5
        
        self.population_gain_per_doctor = 1
        self.population_gain_per_healthy_non_doctor = 1
        self.population_loss_per_zombie = 1
        
        self.morale_bonus_doctor = 0.9
        self.morale_bonus_civilian = 0.6
        self.morale_bonus_generic = 0.2
        self.morale_penalty_per_zombie = 1.0
        
        self.reset()
        
    def reset(self):
        """
        resets scorekeeper on new environment
        """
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
            "supplies": 0
        }
        self.scorekeeper = {
            "killed": 0,
            "saved": 0,
        }
        self.camp = {
            "supplies": 25,
            "food": 25,
            "population": 0,
            "morale": 50.0
        }
        self.remaining_time = self.shift_len  # start full shift
        
        self.all_logs.append(self.logger)
        self.logger = []
        self.assignments["ambulance"] = None
        self.assignments["foraging"] = None
        self.camp_survivors.clear()

    def update_remaining_time(self, time):
        self.remaining_time = time
        if self.remaining_time <= 0:
            self.end_day()
    
    def log(self, humanoid, action):
        """
        logs current action taken against a humanoid
        
        humanoid : the humanoid presented
        action : the action taken
        """
        self.logger.append({"humanoid_class":humanoid.state,
                            "humanoid_fp":humanoid.fp,
                            "action":action,
                            "remaining_time":self.remaining_time,
                            "capacity":self.ambulance_get_current_capacity(0),
                            })
        

    def save_log(self):
        """
        Saves a single log.csv file containing the actions that were taken,and the humanoids presented at the time. 
        Note: will overwrite previous logs
        """
        if len(self.logger) > 0:
            self.all_logs.append(self.logger)
        logs = []
        for i, log in enumerate(self.all_logs):
            log = pd.DataFrame(log)
            log['local_run_id'] = i
            logs.append(log)
        logs = pd.concat(logs, ignore_index=True)
        logs.to_csv('log.csv')
        
    def enough_time(self, action_cost):
        return self.remaining_time >= ActionCost.SCRAM.value + action_cost
    # PLEASE FIX SAVE, SQUISH, AND SKIP TO USE THE ACTION COSTS
    # PLEASE FIX SAVE, SQUISH, AND SKIP TO USE THE ACTION COSTS
    # PLEASE FIX SAVE, SQUISH, AND SKIP TO USE THE ACTION COSTS
    # PLEASE FIX SAVE, SQUISH, AND SKIP TO USE THE ACTION COSTS


    def ambulance_save(self, humanoid):
        """
        saves the humanoid
        updates scorekeeper
        """
        self.log(humanoid, 'save')
        self.remaining_time -= ActionCost.SAVE.value  # Consume time
        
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
        """
        squishes the humanoid
        updates scorekeeper
        """
        self.log(humanoid, 'squish')
        self.remaining_time -= ActionCost.SQUISH.value  # Consume time
        
        if not (humanoid.is_zombie() or humanoid.is_corpse()):
            self.scorekeeper["killed"] += 1

    def ambulance_skip(self, humanoid):
        """
        skips the humanoid
        updates scorekeeper
        """
        self.log(humanoid, 'skip')
        self.remaining_time -= ActionCost.SKIP.value  # Consume time
    
        if humanoid.is_injured():
            self.scorekeeper["killed"] += 1

    def ambulance_scram(self, humanoid = None):
        """
        scrams
        updates scorekeeper
        """
        if humanoid:
            self.log(humanoid, 'scram')
        
        self.remaining_time -= ActionCost.SCRAM.value  # Consume time

        if self.ambulance["zombie"] > 0:
            self.scorekeeper["killed"] += self.ambulance["injured"] + self.ambulance["healthy"]
        else:
            self.scorekeeper["saved"] += self.ambulance["injured"] + self.ambulance["healthy"]
            # add saved humans to roster + population
            for h in self.ambulance["humans"]:
                self.camp_survivors.append(h)
            self.camp["population"] += len(self.ambulance["humans"])

        self.ambulance["zombie"] = 0
        self.ambulance["injured"] = 0
        self.ambulance["healthy"] = 0
        self.ambulance["humans"] = []


    #def forager_
    
    def available_action_space(self):
        """
        returns available action space as a list of bools
        """
        action_dict = {s.value:True for s in ActionState}
        if self.remaining_time <= 0:
            action_dict['save'] = False
            action_dict['squish'] = False
            action_dict['skip'] = False
        if self.ambulance_at_capacity(0):
            action_dict['save'] = False
        return [action_dict[s.value] for s in ActionState]
        
    # do_action or return false if not possible
    def map_do_action(self, idx, humanoid):
        """
        does an action on a humanoid. Intended for RL use.
        
        idx : the action index 
        """
        if idx == 0:
            if self.remaining_time <= 0 or self.ambulance_at_capacity(0):
                return False
            self.ambulance_save(humanoid)
        elif idx == 1:
            if self.remaining_time <= 0:
                return False
            self.ambulance_squish(humanoid)
        elif idx == 2:
            if self.remaining_time <= 0:
                return False
            self.ambulance_skip(humanoid)
        elif idx == 3:
            self.ambulance_scram(humanoid)
        else:
            raise ValueError("action index range exceeded")
        return True
        
    def get_cumulative_reward(self):
        """
        returns cumulative reward (current score)
        Note: the score can be denoted as anything, not set in stone
        """
        killed = self.scorekeeper["killed"]
        saved = self.scorekeeper["saved"] 
        if self.ambulance["zombie"] > 0:
            killed += self.ambulance["injured"] + self.ambulance["healthy"]
        else:
            saved += self.ambulance["injured"] + self.ambulance["healthy"]
        return saved - killed

    def ambulance_get_current_capacity(self, class_type: int):
        if class_type == 0:
            return self.ambulance["zombie"] + self.ambulance["injured"] + self.ambulance["healthy"]

    def ambulance_at_capacity(self, class_type: int):
        if class_type == 0:
            return self.ambulance["zombie"] + self.ambulance["injured"] + self.ambulance["healthy"] >= self.ambulance_capacity

    def get_score(self):
        self.ambulance_scram()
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
        
        # Reset assignments for next day
        self.assignments["ambulance"] = None
        self.assignments["foraging"] = None
        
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
