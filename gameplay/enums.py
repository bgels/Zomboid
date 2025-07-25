from enum import Enum

# Enumeration for Game Scenes
class Scene(Enum):
    AMBULANCE = "ambulance"
    FORAGER = "forager"
    HOME_BASE = "home_base"
    SUMMARY = "summary"
    HISTORICAL_STATS = "historical_stats"
    SUPPLY_RUNNER = "supply_runner" 

# Enumeration for Ambulance Scene States
class State(Enum):
    ZOMBIE = "zombie"
    HEALTHY = "healthy"
    INJURED = "injured"
    CORPSE = "corpse"

class ActionState(Enum):
    SAVE = 'save'
    SQUISH = 'squish'
    SKIP = 'skip'
    SCRAM = 'scram'
    
class ActionCost(Enum):
    SAVE = 0 #30
    SQUISH = 0 #5
    SKIP = 0 #15
    SCRAM = 0 #120
