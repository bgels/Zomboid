import random
import json
import os
from gameplay.enums import State, Profession

#MAP_CLASS_STR_TO_INT = {s.value:i for i,s in enumerate(State)}
#MAP_CLASS_INT_TO_STR = [s.value for s in State] 
# UNUSED ABOVE, FOR NOW?

class Humanoid(object):
    """
    Are they a human or a zombie???
    """
    
    # Class variables to store name lists (loaded once)
    _first_names = None
    _last_names = None
    
    #FULLY GPT GENERATED
    @classmethod
    def _load_names(cls):
        """Load first and last names from JSON files"""
        if cls._first_names is None or cls._last_names is None:
            try:
                current_dir = os.path.dirname(os.path.abspath(__file__))
                
                # first names
                first_names_path = os.path.join(current_dir, '..', 'data', 'first_names.json')
                with open(first_names_path, 'r') as f:
                    cls._first_names = json.load(f)
                
                # last names  
                last_names_path = os.path.join(current_dir, '..', 'data', 'last_names.json')
                with open(last_names_path, 'r') as f:
                    cls._last_names = json.load(f)
                    
                print(f"Loaded {len(cls._first_names)} first names and {len(cls._last_names)} last names")
                
            except FileNotFoundError as e:
                print(f"Warning: Name files not found ({e}). Using default names.")
                cls._first_names = ["Alex", "Jordan", "Taylor", "Casey", "Morgan", "Riley", "Sage", "Quinn"]
                cls._last_names = ["Smith", "Johnson", "Brown", "Davis", "Miller", "Wilson", "Moore", "Anderson"]
            except json.JSONDecodeError as e:
                print(f"Warning: Error reading name files ({e}). Using default names.")
                cls._first_names = ["Alex", "Jordan", "Taylor", "Casey", "Morgan", "Riley", "Sage", "Quinn"]
                cls._last_names = ["Smith", "Johnson", "Brown", "Davis", "Miller", "Wilson", "Moore", "Anderson"]
    
    @classmethod
    def _generate_random_name(cls):
        """Generate a random first and last name"""
        cls._load_names()
        first_name = random.choice(cls._first_names)
        last_name = random.choice(cls._last_names)
        return first_name, last_name

    def __init__(self, fp, state: State | str, value = 0): # State can take in string or State Enum (Enum is preferred)
        self.fp = fp
        self.state: State = state if isinstance(state, State) else State(state)
        
        # Generate random name
        self.first_name, self.last_name = self._generate_random_name()
        
        self.profession = self.roll_profession()
        self.loyalty = self.roll_loyalty()
        self.set_competency()
        self.camp_job = False
        # self.value = value
    
    def get_full_name(self):
        """Return the full name (first + last)"""
        return f"{self.first_name} {self.last_name}"
    
    def get_display_name(self):
        """Return the name for display purposes"""
        return self.get_full_name()

    def roll_profession(self):
        rand_Job = random.random()

        if self.state in (State.ZOMBIE, State.CORPSE): # if statements can be made better, fine for now
            return Profession.NA
        if(rand_Job <= .6): #60% don't have a useful job
            return Profession.CIVILIAN
        elif(rand_Job > .6 and rand_Job <= .7): #10% are scavengers
            return Profession.SCAVENGER
        elif(rand_Job > .7 and rand_Job <= .8): #10% are doctors
            return Profession.DOCTOR
        elif(rand_Job > .8 and rand_Job <= .9): #10% are soldiers
            return Profession.SOLDIER
        else: #10% are criminals
            return Profession.CRIMINAL
        #OPEN TO MORE SUGGESTIONS ON PROFESSIONS THIS IS VERY RUDIMENTARY

    def get_profession(self):
        return self.profession
    
    def roll_loyalty(self): #-1 is bad loyalty, 0 is neutral, 1 is good loyalty
        loyalty = random.random()

        if self.state in (State.ZOMBIE, State.CORPSE):  # if zombie or corpse, then doesn't matter
            return 0

        if(loyalty <= .15): #15% are deceptive
            return -1
        if(loyalty <=.85): #70% are neutrally loyal
            return 0
        #15% are extra loyal, maybe they will learn faster or have a chance to root out deceptive npcs?
        return 1
        
    def get_loyalty(self):
        return self.loyalty
    
    
    def set_competency(self):
        def weighted_choice(choices):
            total = sum(w for _, w in choices)
            r = random.uniform(0, total)
            upto = 0
            for val, weight in choices:
                if upto + weight >= r:
                    return val
                upto += weight

        def default_competency():
            return weighted_choice([
                (1, 0.55),
                (2, 0.40),
                (3, 0.05)
            ])

        if self.profession is Profession.DOCTOR:
            self.ambulance_competency = weighted_choice([
                (1, 0.40),
                (2, 0.40),
                (3, 0.20)
            ])
        else:
            self.ambulance_competency = default_competency()
        
        if self.profession is Profession.SCAVENGER:
            self.foraging_competency = weighted_choice([
                (1, 0.50),
                (2, 0.30),
                (3, 0.20)
            ])
        else:
            self.foraging_competency = default_competency()
        if self.profession is Profession.CRIMINAL:
            self.supply_running_competency = weighted_choice([
                (1, 0.40),
                (2, 0.40),
                (3, 0.20)
            ])
        else:
            self.supply_running_competency = default_competency()


        if self.state in (State.ZOMBIE, State.CORPSE): #if zombies or corpse, doesn't matter
            self.ambulance_competency = 0
            self.supply_running_competency = 0
            self.foraging_competency = 0
    

    def get_competency(self):
        return {'Ambulance Competency': self.ambulance_competency,
                'Supply Running Competency': self.supply_running_competency,
                'Foraging Competency': self.foraging_competency}
    
    def is_zombie(self):  return self.state is State.ZOMBIE
    def is_injured(self): return self.state is State.INJURED
    def is_healthy(self): return self.state is State.HEALTHY
    def is_corpse(self):  return self.state is State.CORPSE
    
    def get_character(self):
        return [
            self.fp,
            self.state.value,
            self.profession.value,
            self.loyalty,
            self.get_competency()
        ]
    
    @staticmethod
    def get_state_idx(class_string):
        return MAP_CLASS_STR_TO_INT[class_string]
    
    @staticmethod
    def get_state_string(class_idx):
        return MAP_CLASS_INT_TO_STR[class_idx]
    
    @staticmethod
    def get_all_states():
        return MAP_CLASS_INT_TO_STR