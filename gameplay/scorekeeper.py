from gameplay.enums import ActionCost, ActionState, Profession, State
import pandas as pd
import datetime
import json
import os
import random
import math

MAP_ACTION_STR_TO_INT = {s.value:i for i,s in enumerate(ActionState)}
MAP_ACTION_INT_TO_STR = [s.value for s in ActionState]


# NOTES
#  Don't exactly know what to do with ambulance assignment, perhaps just morale? or maybe some other new resource; generating a list to autoamtically put into your camp roster is also an option

# Ambulance saving currently doesnt allow zombies to be brought back into the camp roster, we can easily change this
# Ideally we allow zombies to be saved as humanoids to be added to camp roster (so soliders can do a role) / Or we can just fail that ambulance scram if there are zombies in the ambulance if we want to go that route.

#  stats and resources of the camp is calculated at the end of every day. look for end_day() function at the bottom for every calculation
# End day calculations for stat + resource changes are not done, supply running + forager calculation is kinda both together for now

# Foraging currently affects both supplies and food because supply running not implemented yet, should be changed when supply running is implemented

#  The competency stats of the humanoids are not used in the current implementation, but they can be used to affect the foraging/supply running/ambulance actions in the future

class ScoreKeeper(object):
    def __init__(self, shift_len, capacity, data_parser):
        self.shift_len = int(shift_len)  # minutes
        self.ui = None  # Will be set by UI after initialization
        self.console = None  # Will be set to UI console for gameplay messages
        self.data_parser = data_parser

        self.ambulance_capacity = 10 
        self.forager_capacity = 75
        self.supplyrunner_capacity = 100 
        # Retain specific capacities from 'main'
        self.ambulance_capacity = 10 # Main had 10
        self.forager_capacity = 75   # Main had 8
        self.supplyrunner_capacity = 100 # Main had 8
        # Use the 'capacity' argument for general purpose or as initial ambulance_capacity
        # For now, keeping main's specific capacities.
        
        self.actions = 4
        
        self.logger = []
        self.all_logs = [] # Stores logs for each run/day
        
        self.console_history = [] # Tracks all console messages for current session
        self.daily_console_history = [] # Tracks console messages for current day
        
        self.button_history = [] # Tracks button presses for current session
        self.daily_button_history = [] # Tracks button presses for current day
        
        self.day = 1
        self.assignments = {"ambulance": None, "foraging": None, "supply_runner": None}
        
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
        
        self.food_consumption_per_person       = 2

        self.morale_bonus_doctor   = 0.9
        self.morale_bonus_scavenger = 0.6
        self.morale_bonus_civilian = 0.4
        self.morale_bonus_generic  = 0.2
        self.morale_penalty_per_zombie = 1.0

        self.job_cost = 3
        self.zombie_scram_penalty = 5
        self.heal_cost = 3
        self.injured_death_penalty = 3
        self.firing_penalty = 3
        self.starvation_penalty = 5
        self.camp_kick_penalty = 3

        self.reset() # Initial reset when the ScoreKeeper is created
        
    def reset(self):
        """
        Resets scorekeeper's day specific metrics on new day (ambulance, current score, remaining time, current logger).
        """

        if self.logger:
            self.all_logs.append(self.logger)
        self.logger = [] # Start a fresh log for the new day
        
        # Save previous day's console history before resetting
        if hasattr(self, 'daily_console_history') and self.daily_console_history:
            self._save_console_history()
        self.daily_console_history = [] # Start fresh console history for new day
        
        # Save previous day's button history before resetting
        if hasattr(self, 'daily_button_history') and self.daily_button_history:
            self._save_button_history()
        self.daily_button_history = [] # Start fresh button history for new day
        
        self.ambulance = {
            "zombie": 0,
            "injured": 0,
            "healthy": 0,
            "corpse": 0,
            "humans": []
        }

        self.forager = {
            "healthy": 0,
            "unhealthy": 0
        }
        self.supplyrunner = {
            "supplies": 0, # Supplies collected this day (not yet added to camp)
            "weight": 0.0, # Current inventory weight
            "item_count": 0, # Number of items collected
        }
        self.supplyrunner_worker = None # Assigned worker (Humanoid)
        self.supplyrunner_days_on_job = {} # {worker_fp: days_on_job}
        self.supplyrunner_scrammed = False # Track if scram has been done this day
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

    def set_console(self, console):
        """
        Sets the console reference for gameplay messages.
        """
        self.console = console

    def log_gameplay(self, message):
        """
        Logs a gameplay message to both terminal (print) and UI console.
        Also tracks the message in console history.
        """
        timestamp = datetime.datetime.now().isoformat()
        
        print(message)  # Keep original print
        if self.console:
            self.console.log(message)
        
        # Track console message with timestamp
        console_entry = {
            "timestamp": timestamp,
            "message": message
        }
        
        # Add to both daily and overall console history
        if not hasattr(self, 'daily_console_history'):
            self.daily_console_history = []
        if not hasattr(self, 'console_history'):
            self.console_history = []
            
        self.daily_console_history.append(console_entry)
        self.console_history.append(console_entry)

    def log_console_message(self, message):
        """
        Logs a console message directly (for UI elements that call console.log directly).
        This should be called by UI elements when they log to console.
        """
        timestamp = datetime.datetime.now().isoformat()
        
        # Track console message with timestamp
        console_entry = {
            "timestamp": timestamp,
            "message": message
        }
        
        # Add to both daily and overall console history
        if not hasattr(self, 'daily_console_history'):
            self.daily_console_history = []
        if not hasattr(self, 'console_history'):
            self.console_history = []
            
        self.daily_console_history.append(console_entry)
        self.console_history.append(console_entry)

    def log_button_press(self, button_name, scene_name=None):
        """
        Logs a button press with current timestamp and game clock time.
        """
        import datetime
        timestamp = datetime.datetime.now().isoformat()
        
        # Get current game clock time
        clock_time = self.remaining_time
        
        button_entry = {
            "timestamp": timestamp,
            "button_name": button_name,
            "scene_name": scene_name or "unknown",
            "game_clock_time": clock_time,
            "day": self.day
        }
        
        # Add to both daily and overall button history
        if not hasattr(self, 'daily_button_history'):
            self.daily_button_history = []
        if not hasattr(self, 'button_history'):
            self.button_history = []
            
        self.daily_button_history.append(button_entry)
        self.button_history.append(button_entry)

    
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
            self.log_gameplay(f"[AMB]: Loaded zombie into ambulance")
            # Don't add zombies to humans list - they're separate
        elif humanoid.is_injured():
            self.ambulance["injured"] += 1
            self.ambulance["humans"].append(humanoid)
            self.log_gameplay(f"[AMB]: Rescued injured survivor")
        elif humanoid.is_corpse():
            self.ambulance["corpse"] += 1
            self.ambulance["humans"].append(humanoid)
            self.log_gameplay(f"[AMB]: Loaded corpse into ambulance")
        else:
            self.ambulance["healthy"] += 1
            self.ambulance["humans"].append(humanoid)
            self.log_gameplay(f"[AMB]: Rescued healthy survivor")


    def ambulance_squish(self, humanoid):
        self.log(humanoid, 'squish')
        self.remaining_time -= ActionCost.SQUISH.value
        if not (humanoid.is_zombie() or humanoid.is_corpse()):
            self.scorekeeper["killed"] += 1
            self.log_gameplay(f"[AMB]: Ran over human")
        else:
            self.log_gameplay(f"[AMB]: Ran over zombie/corpse")


    def ambulance_skip(self, humanoid):
        self.log(humanoid, 'skip')
        self.remaining_time -= ActionCost.SKIP.value 
        if humanoid.is_injured():
            self.scorekeeper["killed"] += 1
            self.log_gameplay(f"[AMB]: Moving past... Left injured survivor behind.")
        else:
            self.log_gameplay(f"[AMB]: Moving past...")


    def ambulance_scram(self, humanoid=None):
        if humanoid: # having humanoids in ambulance roster is optional for scram
            self.log(humanoid, 'scram')
        self.remaining_time -= ActionCost.SCRAM.value 
        
        # Log scram data before modifying anything
        scram_data = {
            "ambulance_state": dict(self.ambulance),  # Copy current ambulance state
            "camp_population_before": len(self.camp["population"]),
            "remaining_time_before_scram": self.remaining_time + ActionCost.SCRAM.value
        }
        self._save_scram_log("ambulance", scram_data)
        
        print(f"[SCRAM DEBUG] Before scram: ambulance has {self.ambulance['zombie']} zombies, {self.ambulance['injured']} injured, {self.ambulance['healthy']} healthy")
        print(f"[SCRAM DEBUG] Humans in ambulance: {len(self.ambulance['humans'])} humans")
        print(f"[SCRAM DEBUG] Camp population before: {len(self.camp['population'])} people")
        
        total_saved = self.ambulance["injured"] + self.ambulance["healthy"] + self.ambulance["zombie"]
        if total_saved > 0:
            self.log_gameplay(f"[LOG]: Ambulance returned to Base Camp with {total_saved} survivors")
        else:
            self.log_gameplay("[LOG]: Ambulance returned to Base Camp empty")
        
        if self.ambulance["zombie"] > 0:
            print("[SCRAM DEBUG] Zombies detected - all humans killed")
            self.log_gameplay(f"[AMB]: Zombies detected in Ambulance - All humans killed")
            self.scorekeeper["killed"] += self.ambulance["injured"] + self.ambulance["healthy"]
            self.camp["morale"] -= self.zombie_scram_penalty
        else:
            print("[SCRAM DEBUG] No zombies - saving all humans to camp")
            self.log_gameplay(f"[AMB]: No zombies detected in Ambulance - Saving all humans to camp")
            self.scorekeeper["saved"] += self.ambulance["injured"] + self.ambulance["healthy"]
            self.camp["population"].extend(self.ambulance["humans"]) # Use extend to add list items, not list itself
            print(f"[SCRAM DEBUG] Added {len(self.ambulance['humans'])} humans to camp")

        print(f"[SCRAM DEBUG] Camp population after: {len(self.camp['population'])} people")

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
    
    def forager_skip(self):
        self.log_gameplay(f"[FORAGER]: Skipped plant patch")

    def forager_forage(self, plants):
        if plants:
            self.forager["healthy"] += plants.healthy
            self.forager["unhealthy"] += plants.unhealthy
            total_gathered = plants.healthy + plants.unhealthy
            self.log_gameplay(f"[FORAGER]: Gathered {total_gathered} plants ({plants.healthy} healthy, {plants.unhealthy} unhealthy)")
        else:
            self.log_gameplay(f"[FORAGER]: No plants to forage")


    def forager_scram(self):
        # Log scram data before modifying anything
        scram_data = {
            "forager_state": dict(self.forager),  # Copy current forager state
            "camp_food_before": self.camp["food"],
            "forager_capacity": self.forager_capacity,
            "remaining_time": self.remaining_time
        }
        self._save_scram_log("forager", scram_data)
        
        # Handle overflow by discarding excess plants
        total_plants = self.forager["healthy"] + self.forager["unhealthy"]
        if total_plants > self.forager_capacity:
            excess = total_plants - self.forager_capacity
            self.log_gameplay(f"[FORAGER]: Overloaded! Discarding {excess} plants")

            # Proportionally reduce healthy and unhealthy plants
            healthy_ratio = self.forager["healthy"] / total_plants if total_plants > 0 else 0
            healthy_to_keep = int(self.forager_capacity * healthy_ratio)
            unhealthy_to_keep = self.forager_capacity - healthy_to_keep

            self.forager["healthy"] = healthy_to_keep
            self.forager["unhealthy"] = unhealthy_to_keep

        net_food = self.forager["healthy"] - self.forager["unhealthy"]
        self.camp["food"] += net_food

        # Ensure food doesn't go negative
        if self.camp["food"] < 0:
            self.camp["food"] = 0

        total_brought_back = self.forager["healthy"] + self.forager["unhealthy"]
        self.log_gameplay(f"[FORAGER]: Returned to camp with {total_brought_back} plants. Net food: {net_food}")

        print(f"[FORAGER DEBUG] Camp food after foraging: {self.camp['food']}")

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
    def assign_supplyrunner(self, worker):
        """Assign a supply runner worker. Resets days-on-job if new, persists if re-assigned."""
        self.supplyrunner_worker = worker
        fp = getattr(worker, 'fp', None)
        if fp is not None and fp not in self.supplyrunner_days_on_job:
            self.supplyrunner_days_on_job[fp] = 1
        elif fp is not None:
            self.supplyrunner_days_on_job[fp] += 1

    def supplyrunner_collect(self, location):
        """Attempt to collect all items at the current location. Returns (success, message)."""
        if location['has_zombie'] == True or str(location['has_zombie']).upper() == 'TRUE':
            return False, "Zombies present! Cannot collect. Day ends immediately."
        weight = float(location['total_weight'])
        count = int(location['loot_count'])
        if self.supplyrunner["weight"] + weight > 100.0:
            return False, "Inventory full! Cannot collect more."
        self.supplyrunner["weight"] += weight
        self.supplyrunner["item_count"] += count
        self.supplyrunner["supplies"] += count # Supplies = item count for now
        return True, f"Collected {count} items ({weight} lbs)."

    def supplyrunner_clear_zombies(self, location):
        """Clear all zombies at the current location (always succeeds)."""
        location['has_zombie'] = False
        return True, "Zombies cleared!!!"

    def supplyrunner_scram(self):
        """Add collected supplies to camp, reset inventory, and mark scrammed."""
        # Log scram data before modifying anything
        scram_data = {
            "supplyrunner_state": dict(self.supplyrunner),  # Copy current supplyrunner state
            "camp_supplies_before": self.camp["supplies"],
            "supplyrunner_capacity": self.supplyrunner_capacity,
            "remaining_time": self.remaining_time,
            "worker": getattr(self.supplyrunner_worker, 'fp', 'None') if self.supplyrunner_worker else 'None'
        }
        self._save_scram_log("supplyrunner", scram_data)
        
        self.camp["supplies"] += self.supplyrunner["supplies"]
        self.supplyrunner["supplies"] = 0
        self.supplyrunner["weight"] = 0.0
        self.supplyrunner["item_count"] = 0
        self.supplyrunner["locations"] = []
        self.supplyrunner_scrammed = True
        return True, "Returned to base with supplies."
    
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
            if self.camp["supplies"] - self.job_cost < 0:
                self.log_gameplay("Not enough supplies, forager did not deploy")
            else:
                self.camp["supplies"] -= self.job_cost
                if forager.loyalty == -1 or forager.foraging_competency == 1:
                    self.camp["food"] += random.randint(5, 16)
                elif forager.foraging_competency == 2:
                    self.camp["food"] += math.floor(random.randint(5, 16) * 1.5)
                elif forager.foraging_competency == 3:
                    self.camp["food"] += math.floor(random.randint(5, 16) * 2.5)
                elif forager.foraging_competency == 4:
                    self.camp["food"] += math.floor(random.randint(5, 16) * 4)
                elif forager.foraging_competency >= 5:
                    self.camp["food"] += math.floor(random.randint(5, 16) * 6)
                if forager.foraging_competency < 5:
                    if forager.loyalty == 0:
                        if(random.random() > .8):
                            forager.foraging_competency += 1
                    elif forager.loyalty == 1:
                        if(random.random() > .6):
                            forager.foraging_competency += 1

        
        # supply runner calculation second
        
        supplyrunner = self.supplyrunner_worker
        if supplyrunner:
            if self.camp["supplies"] - self.job_cost < 0:
                self.log_gameplay("Not enough supplies, supply runner did not deploy")
            else:
                self.camp["supplies"] -= self.job_cost
                if supplyrunner.loyalty == -1 or supplyrunner.supply_running_competency == 1:
                    self.camp["supplies"] += random.randint(1, 11)
                elif supplyrunner.supply_running_competency == 2:
                    self.camp["supplies"] += math.floor(random.randint(1, 11) * 1.4)
                elif supplyrunner.supply_running_competency == 3:
                    self.camp["supplies"] += math.floor(random.randint(1, 11) * 2)
                elif supplyrunner.supply_running_competency == 4:
                    self.camp["supplies"] += math.floor(random.randint(1, 11) * 2.7)
                elif supplyrunner.supply_running_competency >= 5:
                    self.camp["supplies"] += math.floor(random.randint(1, 11) * 3.5)
                if supplyrunner.supply_running_competency < 5:
                    if forager.loyalty == 0:
                        if(random.random() > .8):
                            forager.foraging_competency += 1
                    elif forager.loyalty == 1:
                        if(random.random() > .6):
                            forager.foraging_competency += 1
    
        # Auto-scram if not already done
        if not self.supplyrunner_scrammed:
            self.supplyrunner_scram()
        self.supplyrunner_scrammed = False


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

        if ambulance_worker:
            if self.camp["supplies"] - self.job_cost < 0:
                self.log_gameplay("Not enough supplies, ambulance did not deploy")
            else:
                self.camp["supplies"] -= self.job_cost
                zombie_chance = 0
                if ambulance_worker.loyalty == -1:
                    zombie_chance = .2
                elif ambulance_worker.ambulance_competency == 1:
                    zombie_chance = .1
                elif ambulance_worker.ambulance_competency == 2:
                    zombie_chance = .05
                elif ambulance_worker.ambulance_competency == 3:
                    zombie_chance = .01
                if (random.random() < zombie_chance):
                    self.camp["morale"] -= self.zombie_scram_penalty
                    self.log_gameplay("Oh no! Ambulance brought back zombies!")
                elif ambulance_worker.loyalty == -1 or ambulance_worker.ambulance_competency == 1:
                    for x in range(random.randint(0, 3)):
                        human = self.data_parser.get_random(0)
                        if human.is_zombie() or human.is_corpse():
                            x -= 1
                        else:
                            self.ambulance_save(human)
                elif ambulance_worker.ambulance_competency == 2:
                    for x in range(random.randint(1, 4)):
                        human = self.data_parser.get_random(0)
                        if human.is_zombie() or human.is_corpse():
                            x -= 1
                        else:
                            self.ambulance_save(human)
                elif ambulance_worker.ambulance_competency == 3:
                    for x in range(random.randint(2, 5)):
                        human = self.data_parser.get_random(0)
                        if human.is_zombie() or human.is_corpse():
                            x -= 1
                        else:
                            self.ambulance_save(human)
                elif ambulance_worker.ambulance_competency == 4:
                    for x in range(random.randint(3, 6)):
                        human = self.data_parser.get_random(0)
                        if human.is_zombie() or human.is_corpse():
                            x -= 1
                        else:
                            self.ambulance_save(human)
                elif ambulance_worker.ambulance_competency >= 5:
                    for x in range(random.randint(4, 7)):
                        human = self.data_parser.get_random(0)
                        if human.is_zombie() or human.is_corpse():
                            x -= 1
                        else:
                            self.ambulance_save(human)
                self.ambulance_scram()
                # --- Before injury removal ---
                print('DEBUG: Population before injury removal:', [(h.first_name, h.last_name, getattr(h, 'state', None)) for h in self.camp["population"]])
                to_remove = []
                for human in self.camp["population"]:
                    print(f'DEBUG: Checking for injury: {human.first_name} {human.last_name}, state={getattr(human, "state", None)}, is_injured={getattr(human, "is_injured", None) if callable(getattr(human, "is_injured", None)) else human.is_injured}')
                    if human.is_injured():
                        if self.camp["supplies"] - self.heal_cost < 0:
                            self.log_gameplay(f"Not enough supplies, {human.first_name} {human.last_name} died to their injuries.")
                            to_remove.append(human)
                            self.camp["morale"] -= self.injured_death_penalty
                        else:
                            self.camp["supplies"] -= self.heal_cost
                            human.state = State.HEALTHY
                for human in to_remove:
                    self.camp["population"].remove(human)
                print('DEBUG: Population after injury removal:', [(h.first_name, h.last_name, getattr(h, 'state', None)) for h in self.camp["population"]])
                # --- End injury removal ---
        else:
            to_remove = []
            for human in self.camp["population"]:
                if human.is_injured():
                    self.log_gameplay(human.first_name + " " + human.last_name + " died to their injuries.")
                    to_remove.append(human)
                    self.camp["morale"] -= self.injured_death_penalty
            for human in to_remove:
                self.camp["population"].remove(human)





        # food
        total_people = len(self.camp["population"])
        consumption = int(total_people * self.food_consumption_per_person)
        # --- Before starvation removal ---
        print('DEBUG: Population before starvation removal:', [(h.first_name, h.last_name, getattr(h, 'state', None)) for h in self.camp["population"]])
        if self.camp["food"] - consumption < 0:
            dead = math.ceil((consumption - self.camp["food"]) / self.food_consumption_per_person)
            for x in range(dead):
                if not self.camp["population"]:
                    break
                died = random.choice(self.camp["population"])
                print(f'DEBUG: Starvation death: {died.first_name} {died.last_name}, state={getattr(died, "state", None)}')
                self.log_gameplay(f"{died.first_name} {died.last_name} died to starvation.")
                self.camp["population"].remove(died)
                self.camp["morale"] -= self.starvation_penalty
                # Remove from assignments if they were assigned
                for role, assigned in self.assignments.items():
                    if assigned == died:
                        self.assignments[role] = None
            self.camp["food"] = 0
        else:
            self.camp["food"] -= consumption
        print('DEBUG: Population after starvation removal:', [(h.first_name, h.last_name, getattr(h, 'state', None)) for h in self.camp["population"]])
        # --- End starvation removal ---
        self.camp["morale"] += len(self.camp["population"]) * .2

        # Save daily stats to local file
        self._save_daily_stats_to_local_file()
        # Save console history for the day
        self._save_console_history()
        # Save button history for the day
        self._save_button_history()
        self.day += 1
        print(f"End of day {self.day-1}: morale={self.camp['morale']:.1f}, food={self.camp['food']}, supplies={self.camp['supplies']}")
        self.log_gameplay(f"[LOG]: ENDING DAY.")
        self.log_gameplay(f"[LOG]: Morale: {self.camp['morale']:.1f}, Food: {self.camp['food']}, Supplies: {self.camp['supplies']}")
        self.log_gameplay(f"[LOG]: === Day {self.day-1} Complete ===")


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
            history_file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'logs', 'game_history.json')
            
            # Use scorekeeper data directly since ambulance_scram has already been called
            final_scores = self.scorekeeper  # this returns a dict with 'saved' and 'killed'
            camp_snapshot = self.camp

            timestamp_str = datetime.datetime.now().isoformat()
            
            # Ensure all values are properly set with defaults
            daily_stats_data = {
                "timestamp": timestamp_str,
                "dayNumber": self.day,  # Use day - 1 since we increment day at end of end_day
                "saved": int(final_scores.get("saved", 0)),
                "killed": int(final_scores.get("killed", 0)),
                "supplies": int(camp_snapshot.get("supplies", 0)),
                "food": int(camp_snapshot.get("food", 0)),
                "morale": float(camp_snapshot.get("morale", 0.0)),
                "population": int(len(camp_snapshot.get("population", []))),
                "gameMode": "user",
            }

            # Debug print to check values before saving
            print(f"Debug: Saving daily stats: {daily_stats_data}")

            historical_data = []
            if os.path.exists(history_file_path):
                with open(history_file_path, 'r') as f:
                    try:
                        content = f.read().strip()
                        if content:
                            existing_data = json.loads(content)
                            if isinstance(existing_data, list):
                                historical_data = existing_data
                            else:
                                print(f"Warning: History file '{history_file_path}' contains invalid format (not a list). Starting new history.")
                        else:
                            print(f"Warning: History file '{history_file_path}' is empty. Starting new history.")
                    except json.JSONDecodeError as json_error:
                        print(f"Warning: History file '{history_file_path}' is malformed: {json_error}. Starting new history.")
            
            historical_data.append(daily_stats_data)

            # Write to a temporary file first, then rename to avoid corruption
            temp_file_path = history_file_path + '.tmp'
            with open(temp_file_path, 'w') as f:
                json.dump(historical_data, f, indent=4, ensure_ascii=False)
                f.flush()  # Ensure data is written to disk
                os.fsync(f.fileno())  # Force write to disk
            
            # Atomic rename operation
            if os.path.exists(history_file_path):
                backup_path = history_file_path + '.backup'
                if os.path.exists(backup_path):
                    os.remove(backup_path)
                os.rename(history_file_path, backup_path)
            
            os.rename(temp_file_path, history_file_path)
            
            print(f"Local Storage: Daily stats for Day {self.day - 1} saved successfully to {history_file_path}")

        except Exception as e:
            print(f"Local Storage Error: Failed to save daily stats: {e}")
            import traceback
            traceback.print_exc()

    def _save_console_history(self):
        """
        Saves the current day's console history to the console_history.json file.
        It reads existing data, appends the new data, and then writes the complete list.
        """
        try:
            # Path for the console history JSON file
            console_history_file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'logs', 'console_history.json')
            
            # Create the data structure for this day's console history
            daily_console_data = {
                "timestamp": datetime.datetime.now().isoformat(),
                "dayNumber": self.day,
                "messages": self.daily_console_history
            }

            historical_console_data = []
            if os.path.exists(console_history_file_path):
                with open(console_history_file_path, 'r') as f:
                    try:
                        existing_data = json.load(f)
                        if isinstance(existing_data, list):
                            historical_console_data = existing_data
                        else:
                            print(f"Warning: Console history file '{console_history_file_path}' contains invalid format (not a list). Starting new history.")
                    except json.JSONDecodeError:
                        print(f"Warning: Console history file '{console_history_file_path}' is empty or malformed. Starting new history.")
            
            historical_console_data.append(daily_console_data)

            with open(console_history_file_path, 'w') as f:
                json.dump(historical_console_data, f, indent=4)
            
            print(f"Console History: Day {self.day} console messages saved successfully to {console_history_file_path}")

        except Exception as e:
            print(f"Console History Error: Failed to save console history: {e}")

    def _save_button_history(self):
        """
        Saves the current day's button history to the data/buttonHistory.json file.
        """
        try:
            # Path for the button history JSON file
            button_history_file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'logs', 'buttonHistory.json')
            
            # Create the data structure for this day's button history
            daily_button_data = {
                "timestamp": datetime.datetime.now().isoformat(),
                "dayNumber": self.day,
                "button_presses": self.daily_button_history
            }

            historical_button_data = []
            if os.path.exists(button_history_file_path):
                with open(button_history_file_path, 'r') as f:
                    try:
                        existing_data = json.load(f)
                        if isinstance(existing_data, list):
                            historical_button_data = existing_data
                        else:
                            print(f"Warning: Button history file '{button_history_file_path}' contains invalid format (not a list). Starting new history.")
                    except json.JSONDecodeError:
                        print(f"Warning: Button history file '{button_history_file_path}' is empty or malformed. Starting new history.")
            
            historical_button_data.append(daily_button_data)

            # Ensure directory exists
            os.makedirs(os.path.dirname(button_history_file_path), exist_ok=True)
            
            with open(button_history_file_path, 'w') as f:
                json.dump(historical_button_data, f, indent=4)
            
            print(f"Button History: Day {self.day} button presses saved successfully to {button_history_file_path}")

        except Exception as e:
            print(f"Button History Error: Failed to save button history: {e}")

    def save_final_console_history(self):
        """
        Saves any remaining console history when the game ends.
        This ensures we don't lose any console messages if the game ends mid-day.
        """
        if hasattr(self, 'daily_console_history') and self.daily_console_history:
            self._save_console_history()

    def _save_scram_log(self, scram_type, scram_data):
        """
        Saves scram action logs to data/scram.json
        """
        try:
            # Path for the scram log JSON file
            scram_log_file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'logs', 'scram.json')
            
            # Create the data structure for this scram action
            scram_entry = {
                "timestamp": datetime.datetime.now().isoformat(),
                "dayNumber": self.day,
                "game_clock_time": self.remaining_time,
                "scram_type": scram_type,
                "scram_data": scram_data
            }

            scram_history = []
            if os.path.exists(scram_log_file_path):
                with open(scram_log_file_path, 'r') as f:
                    try:
                        existing_data = json.load(f)
                        if isinstance(existing_data, list):
                            scram_history = existing_data
                        else:
                            print(f"Warning: Scram log file '{scram_log_file_path}' contains invalid format (not a list). Starting new log.")
                    except json.JSONDecodeError:
                        print(f"Warning: Scram log file '{scram_log_file_path}' is empty or malformed. Starting new log.")
            
            scram_history.append(scram_entry)

            # Ensure directory exists
            os.makedirs(os.path.dirname(scram_log_file_path), exist_ok=True)
            
            with open(scram_log_file_path, 'w') as f:
                json.dump(scram_history, f, indent=4)
            
            print(f"Scram Log: {scram_type} scram logged successfully to {scram_log_file_path}")

        except Exception as e:
            print(f"Scram Log Error: Failed to save scram log: {e}")

    def camp_kick(self, humanoid):
        """Remove a humanoid from camp["population"] (exile them)"""
        if humanoid in self.camp["population"]:
            self.camp["population"].remove(humanoid)
            print(f"[KICK] {humanoid.fp} removed from camp")
            self.log_gameplay(f"[CAMP]: Exiled {humanoid.fp.split('/')[-1]} from camp")
            self.camp["morale"] -= self.camp_kick_penalty

            # Remove from assignments if they were assigned
            for role, assigned in self.assignments.items():
                if assigned == humanoid:
                    self.assignments[role] = None

    def camp_kill(self, humanoid):
        """Kill a humanoid (remove from camp and update killed count)"""
        if humanoid in self.camp["population"]:
            self.camp["population"].remove(humanoid)
            self.scorekeeper["killed"] += 1
            print(f"[KILL] {humanoid.fp} killed")
            self.log_gameplay(f"[CAMP]: Executed {humanoid.fp.split('/')[-1]}")
            
            # Remove from assignments if they were assigned
            for role, assigned in self.assignments.items():
                if assigned == humanoid:
                    self.assignments[role] = None
    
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
        if class_type == 0:
            return self.ambulance["zombie"] + self.ambulance["injured"] + self.ambulance["healthy"]
        if class_type == 1:
            if self.forager["healthy"] + self.forager["unhealthy"] > self.forager_capacity:
                return self.forager_capacity
            return self.forager["healthy"] + self.forager["unhealthy"]
        if class_type == 2:
            return self.supplyrunner["weight"]

    def at_capacity(self, class_type: int):
        # class_type is unused here since this method is specific to ambulance.
        if class_type == 0:
            return self.ambulance["zombie"] + self.ambulance["injured"] + self.ambulance["healthy"] >= self.ambulance_capacity
        if class_type == 1:
            return self.forager["healthy"] + self.forager["unhealthy"] >= self.forager_capacity
        if class_type == 2:
            return self.supplyrunner["weight"] >= self.supplyrunner_capacity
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
