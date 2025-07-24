from enum import Enum

# Enumeration for Game Scenes
class Scene(Enum):
    AMBULANCE = "ambulance"
    FORAGER = "forager"
    HOME_BASE = "home_base"
    SUMMARY = "summary"
    HISTORICAL_STATS = "historical_stats"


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
    SAVE = 30
    SQUISH = 5
    SKIP = 15
    SCRAM = 120
