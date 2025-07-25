from enum import Enum

# Enumeration for Game Scenes
class Scene(Enum):
    AMBULANCE = "ambulance"
    FORAGER = "forager"
    HOME_BASE = "home_base"

# Enumeration for Humanoid
class Profession(Enum):
    CIVILIAN = "civilian"
    DOCTOR   = "doctor"
    SOLDIER  = "soldier"
    CRIMINAL = "criminal"
    NA       = "n/a"

class State(Enum):
    ZOMBIE = "zombie"
    HEALTHY = "healthy"
    INJURED = "injured"
    CORPSE = "corpse"


# Enumeration for Ambulance Scene States

class ActionState(Enum):
    SAVE = 'save'
    SQUISH = 'squish'
    SKIP = 'skip'
    SCRAM = 'scram'
    
class ActionCost(Enum):
    SAVE = 30
    SQUISH = 5
    SKIP = 15
    SCRAM = 120
