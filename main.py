import argparse
import os
# Removed Firebase imports as we are not using Firebase
# import json
# from firebase_admin import credentials, initialize_app, firestore, auth, exceptions
# import uuid # Not needed for Firebase user ID generation

from endpoints.data_parser import DataParser
from endpoints.heuristic_interface import HeuristicInterface
from endpoints.training_interface import TrainInterface
from endpoints.inference_interface import InferInterface

from gameplay.scorekeeper import ScoreKeeper
from gameplay.ui import UI
from gameplay.enums import ActionCost
from model_training.rl_training import train

class Main(object):
    """
    Base class for the SGAI 2023 game
    """
    def __init__(self, mode, log):
        print("Main: Main class __init__ started.")

        # --- NO FIREBASE INITIALIZATION ---
        # Removing all Firebase related initialization.
        # db, user_id, app_id will no longer be passed to UI.
        self.db = None
        self.user_id = None
        self.app_id = "your-game-app-id-local" # A fixed app ID for local file paths
        print("Main: Firebase not in use. Using local file storage for stats.")


        self.data_fp = os.getenv("SGAI_DATA", default='data')
        print(f"Main: Data file path determined: {self.data_fp}")

        if not os.path.isdir(self.data_fp):
            print(f"Error: Data directory not found at '{self.data_fp}'. Please ensure your 'data' folder exists at the project root or SGAI_DATA environment variable is set correctly.")
            return

        try:
            self.data_parser = DataParser(self.data_fp)
            print("Main: DataParser initialized successfully.")
        except Exception as e:
            print(f"Error: Failed to initialize DataParser: {e}")
            print(f"Ensure '{os.path.join(self.data_fp, 'consolidated_metadata.csv')}' exists and is readable.")
            return

        shift_length = 720
        capacity = 10 # This capacity might be used for ScoreKeeper's __init__ but is overridden by specific capacities later
        try:
            # ScoreKeeper's __init__ now uses fixed capacities for ambulance/forager/supplyrunner
            self.scorekeeper = ScoreKeeper(shift_length, capacity, self.data_parserg)
            print("Main: ScoreKeeper initialized successfully.")
        except Exception as e:
            print(f"Error: Failed to initialize ScoreKeeper: {e}")
            return

        if mode == 'heuristic':
            print("Main: Running in 'heuristic' mode.")
            simon = HeuristicInterface(None, None, None, display = False)
            while len(self.data_parser.unvisited[0]) > 0: # unvisited[0] for ambulance data
                if self.scorekeeper.remaining_time <= 0:
                    print('Ran out of time')
                    break
                else:
                    # humanoid = self.data_parser.get_random() # Original call
                    # REPLACED: get_random now needs class_type. Assuming 0 for ambulance/heuristic mode
                    humanoid = self.data_parser.get_random(class_type=0) 
                    
                    # Resolved conflict: uses ambulance_at_capacity()
                    simon.suggest(humanoid, self.scorekeeper.ambulance_at_capacity(class_type=0))
                    
                    action = ActionCost[simon.text]
                    if action == ActionCost.SKIP:
                        # Resolved: uses ambulance_skip()
                        self.scorekeeper.ambulance_skip(humanoid)
                    elif action == ActionCost.SQUISH:
                        # Resolved: uses ambulance_squish()
                        self.scorekeeper.ambulance_squish(humanoid)
                    elif action == ActionCost.SAVE:
                        # Resolved: uses ambulance_save()
                        self.scorekeeper.ambulance_save(humanoid)
                    elif action == ActionCost.SCRAM:
                        # Resolved: uses ambulance_scram()
                        self.scorekeeper.ambulance_scram(humanoid)
                    else:
                        raise ValueError("Invalid action suggested")
            if log:
                self.scorekeeper.save_log()
            print("RL equiv reward:",self.scorekeeper.get_cumulative_reward())
            print(self.scorekeeper.get_score())
        elif mode == 'train':
            print("Main: Running in 'train' mode.")
            env = TrainInterface(None, None, None, self.data_parser, self.scorekeeper, display=False,)
            train(env)
        elif mode == 'infer':
            print("Main: Running in 'infer' mode.")
            simon = InferInterface(None, None, None, self.data_parser, self.scorekeeper, display=False,)
            while len(simon.data_parser.unvisited[0]) > 0: # Assuming infer also operates on ambulance data
                if simon.scorekeeper.remaining_time <= 0:
                    break
                else:
                    humanoid = self.data_parser.get_random(class_type=0) # Added class_type=0
                    simon.act(humanoid)
            self.scorekeeper = simon.scorekeeper
            if log:
                self.scorekeeper.save_log()
            print("RL equiv reward:",self.scorekeeper.get_cumulative_reward())
            print(self.scorekeeper.get_score())
        else: # Launch UI gameplay (mode == 'user' by default)
            print("Main: Launching UI gameplay mode.")
            # db, user_id, app_id are no longer passed as they are not used for local storage
            self.ui = UI(self.data_parser, self.scorekeeper, self.data_fp, log = log, suggest = True)
            print("Main: UI instance created. If no window, check UI class prints.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        prog='python3 main.py',
        description='What the program does',
        epilog='Text at the bottom of help')
    parser.add_argument('-m', '--mode', type=str, default = 'user', choices = ['user','heuristic','train','infer'],)
    parser.add_argument('-l', '--log', type=bool, default = False)
    args = parser.parse_args()
    
    print("main.py: Script execution started.")
    Main(args.mode, args.log)
    print("main.py: Script execution finished.")
