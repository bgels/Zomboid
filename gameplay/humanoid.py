import random
from gameplay.enums import State

MAP_CLASS_STR_TO_INT = {s.value:i for i,s in enumerate(State)}
MAP_CLASS_INT_TO_STR = [s.value for s in State]

class Humanoid(object):
    """
    Are they a human or a zombie???
    """

    def __init__(self, fp, state, value = 0):
        self.fp = fp
        self.state = state
        self.profession = self.set_profession()
        self.loyalty = self.set_loyalty()
        self.set_competency()
        print(self.get_character())
        # self.value = value

    def set_profession(self):
        rand_Job = random.random()

        if(self.state == 'zombie' or self.state == 'corpse'): #if zombie or corpse, then doesn't matter
            return 'N/A'

        if(rand_Job <= .7): #70% don't have a useful job
            return 'Civilian'
        elif(rand_Job > .7 and rand_Job <= .8): #10% are doctors
            return 'Doctor'
        elif(rand_Job > .8 and rand_Job <= .9): #10% are soldiers
            return 'Soldier'
        else: #10% are criminals
            return 'Criminal'
        #OPEN TO MORE SUGGESTIONS ON PROFESSIONS THIS IS VERY RUDIMENTARY

    def get_profession(self):
        return self.profession
    
    def set_loyalty(self): #-1 is bad loyalty, 0 is neutral, 1 is good loyalty
        loyalty = random.random()

        if(self.state == 'zombie' or self.state == 'corpse'): #if zombie or corpse, then doesn't matter
            return 0

        if(loyalty <= .15): #15% are deceptive
            return -1
        elif(loyalty > .15 and loyalty <=.85): #70% are neutrally loyal
            return 0
        else: #15% are extra loyal, maybe they will learn faster or have a chance to root out deceptive npcs?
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

        if self.profession == "Doctor":
            self.ambulance_competency = weighted_choice([
                (1, 0.40),
                (2, 0.40),
                (3, 0.20)
            ])
        else:
            self.ambulance_competency = default_competency()

        if self.profession == "Criminal":
            self.supply_running_competency = weighted_choice([
                (1, 0.40),
                (2, 0.40),
                (3, 0.20)
            ])
        else:
            self.supply_running_competency = default_competency()

        self.foraging_competency = default_competency()

        if(self.state  == 'zombie' or self.state == 'corpse'): #if zombies or corpse, doesn't matter
            self.ambulance_competency = 0
            self.supply_running_competency = 0
            self.foraging_competency = 0

    def get_competency(self):
        return {'Ambulance Competency': self.ambulance_competency,
                'Supply Running Competency': self.supply_running_competency,
                'Foraging Competency': self.foraging_competency}
        

    def is_zombie(self):
        return self.state == State.ZOMBIE.value

    def is_injured(self):
        return self.state == State.INJURED.value

    def is_healthy(self):
        return self.state == State.HEALTHY.value

    def is_corpse(self):
        return self.state == State.CORPSE.value
    
    def get_character(self):
        return [self.fp, self.state, self.get_profession(), self.get_loyalty(), self.get_competency()]
    
    @staticmethod
    def get_state_idx(class_string):
        return MAP_CLASS_STR_TO_INT[class_string]
    
    @staticmethod
    def get_state_string(class_idx):
        return MAP_CLASS_INT_TO_STR[class_idx]
    
    @staticmethod
    def get_all_states():
        return MAP_CLASS_INT_TO_STR

