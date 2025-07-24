import argparse
import os
import json 
from firebase_admin import credentials, initialize_app, firestore, auth 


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

        # --- NEW: FIREBASE INITIALIZATION ---
        self.db = None # Initialize Firestore database object
        self.auth = None # Initialize Firebase Auth object
        self.user_id = None # To store the authenticated user ID
        self.app_id = os.getenv('__app_id', 'default-app-id') # Get app ID from environment

        print("Main: Attempting Firebase initialization...")
        try:
            # The __firebase_config and __initial_auth_token are provided by the Canvas environment.
            # We need to parse them and use them to initialize Firebase Admin SDK.
            firebase_config_str = os.getenv('__firebase_config')
            initial_auth_token_str = os.getenv('__initial_auth_token')

            if firebase_config_str:
                firebase_config = json.loads(firebase_config_str)
                if not firestore._apps: # _apps is a private but useful way to check if an app exists
                    initialize_app(options=firebase_config) # Initialize Firebase Admin SDK
                self.db = firestore.client()
                print("Main: Firebase App and Firestore initialized.")

                # Authentication
                if initial_auth_token_str:
                    
                    print("Main: Using __initial_auth_token (Firebase Admin doesn't directly 'sign in' with it like client SDK).")
                    
                    self.user_id = "default_user_python" # Placeholder. This needs to be dynamic.
                    
                    import uuid
                    self.user_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, self.app_id + "user")) # Stable pseudo-UUID for user
                    print(f"Main: User ID for Firestore: {self.user_id}")

                else:
                    # No initial auth token, might be an anonymous user or unauthenticated
                    print("Main: No __initial_auth_token found. Using a generated unique ID for Firestore.")
                    import uuid
                    self.user_id = str(uuid.uuid4()) # Truly random for anonymous
                    print(f"Main: Generated anonymous User ID: {self.user_id}")

            else:
                print("Main: __firebase_config not found. Firestore will not be available.")
        except Exception as e:
            print(f"Main: Error initializing Firebase: {e}")
            print("Main: Firestore and Auth will not be available.")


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
        capacity = 10
        try:
            self.scorekeeper = ScoreKeeper(shift_length, capacity)
            print("Main: ScoreKeeper initialized successfully.")
        except Exception as e:
            print(f"Error: Failed to initialize ScoreKeeper: {e}")
            return

        if mode == 'heuristic':
            print("Main: Running in 'heuristic' mode.")
            simon = HeuristicInterface(None, None, None, display = False)
            while len(self.data_parser.unvisited) > 0:
                if self.scorekeeper.remaining_time <= 0:
                    print('Ran out of time')
                    break
                else:
                    humanoid = self.data_parser.get_random()
                    simon.suggest(humanoid, self.scorekeeper.at_capacity())
                    action = ActionCost[simon.text]
                    if action == ActionCost.SKIP:
                        self.scorekeeper.skip(humanoid)
                    elif action == ActionCost.SQUISH:
                        self.scorekeeper.squish(humanoid)
                    elif action == ActionCost.SAVE:
                        self.scorekeeper.save(humanoid)
                    elif action == ActionCost.SCRAM:
                        self.scorekeeper.scram(humanoid)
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
            while len(simon.data_parser.unvisited) > 0:
                if simon.scorekeeper.remaining_time <= 0:
                    break
                else:
                    humanoid = self.data_parser.get_random()
                    simon.act(humanoid)
            self.scorekeeper = simon.scorekeeper
            if log:
                self.scorekeeper.save_log()
            print("RL equiv reward:",self.scorekeeper.get_cumulative_reward())
            print(self.scorekeeper.get_score())
        else: # Launch UI gameplay (mode == 'user' by default)
            print("Main: Launching UI gameplay mode.")
            # Pass the Firestore db and user_id to the UI constructor
            self.ui = UI(self.data_parser, self.scorekeeper, self.data_fp, log = log, suggest = True,
                         db=self.db, user_id=self.user_id, app_id=self.app_id) # <--- UPDATED UI CALL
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