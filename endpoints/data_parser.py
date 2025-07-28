import random
import pandas as pd
from gameplay.humanoid import Humanoid
from gameplay.plants import Plants
from gameplay.enums import State
import os


class DataParser(object):
    """
    Parses the input data photos and assigns their file locations to a dictionary for later access.
    Manages the pool of humanoids/data for different game contexts (e.g., Ambulance, Forager, Supply Runner).
    """

    def __init__(self, data_fp, metadata_fn=["ambulance_consolidated_metadata.csv", "forager_consolidated_metadata.csv", "supplyrunner_consolidated_metadata.csv"]):
        """
        Initializes the DataParser for multiple data sources.

        Args:
            data_fp (str): Location of the folder in which the metadata CSV files are located.
            metadata_fn (list): A list of names of the metadata CSV files for different contexts.
        """
        self.fp = data_fp
        self.df = [] # List to hold pandas DataFrames for each metadata file
        self.unvisited = [] # List of lists of unvisited indices for each DataFrame
        self.visited = [] # List of lists of visited indices for each DataFrame

        for x in range(len(metadata_fn)):
            current_metadata_fp = os.path.join(data_fp, metadata_fn[x])
            if 'supplyrunner' in metadata_fn[x]:
                current_df = pd.read_csv(current_metadata_fp, delimiter='\\t')
            else:
                current_df = pd.read_csv(current_metadata_fp)
            self.df.append(current_df)
            self.unvisited.append(current_df.index.to_list())
            self.visited.append([]) # Initialize visited list for this type

        print("DataParser: Initialized with multiple data sources.")
        # print(self.unvisited) # Keep for initial debugging if needed

    def reset(self):
        """
        Resets the lists of visited and unvisited humanoids/data points for all
        data sources, making all entries available again.
        """
        for x in range(len(self.df)):
            self.unvisited[x] = self.df[x].index.to_list()
            self.visited[x] = []
        print("DataParser: All humanoid/data lists reset (all entries available again).")
        
    def reset_day_data(self):
        """
        Public method called by the UI to reset the DataParser for a new game day.
        It delegates to the internal 'reset' method to make all humanoids available again.
        """
        self.reset()
        
    def get_random(self, class_type: int):
        """
        Gets and returns a random humanoid object (without replacement) from the specified
        unvisited pool (based on class_type index).

        Args:
            class_type (int): An integer representing the index of the data source to use:
                              0 for Ambulance, 1 for Forager, 2 for Supply Runner.

        Returns:
            Humanoid: A Humanoid object representing the selected entry.
        
        Raises:
            ValueError: If no humanoids remain in the specified pool or if class_type is invalid.
        """
        if not (0 <= class_type < len(self.unvisited)):
            raise ValueError(f"Invalid class_type: {class_type}. Must be between 0 and {len(self.unvisited)-1}.")
        
        index = random.choice(self.unvisited[class_type]) # Select a random index from the specific pool
        self.unvisited[class_type].remove(index) # Remove it from unvisited
        self.visited[class_type].append(index) # Add it to visited

        datarow = self.df[class_type].iloc[index] # Get the data for the selected entry from the specific DataFrame

        # print(self.visited) # Keep for initial debugging if needed

        # Assuming all class_types return data that can be converted to a Humanoid state
        # The datarow_to_state function should be able to handle this.
        if class_type == 0:
            state = datarow_to_state(datarow)

            humanoid = Humanoid(fp=datarow['Filename'],
                                state=state)
            return humanoid
        if class_type == 1:
            plants = Plants(fp = datarow['Filename'],
                            healthy = datarow['Healthy'],
                            unhealthy = datarow['Unhealthy'])
            return plants
        if class_type == 2:
            # For supply runner, return a dict with all relevant fields
            location = {
                'has_zombie': datarow['has_zombie'],
                'loot_count': datarow['loot_count'],
                'total_weight': datarow['total_weight'],
                'filename': datarow['filename']
            }
            return location


# This helper function remains outside the class.
def datarow_to_state(datarow):
    """
    Takes in a row of a pandas dataframe and returns the class of the humanoid.

    Args:
        datarow (pd.Series): A row of the metadata dataframe.

    Returns:
        str: The state of the humanoid (e.g., 'healthy', 'injured', 'zombie', 'corpse').
    """
    # Ensure 'Class' and 'Injured' columns exist in the datarow
    img_class = datarow.get('Class', 'Default') # Default to 'Default' if column missing
    img_injured = datarow.get('Injured', False) # Default to False if column missing
    
    if img_class == 'Default':
        state = State.HEALTHY.value
        if img_injured:
            state = State.INJURED.value
    else: # Assuming 'Zombie' or similar for non-Default
        state = State.ZOMBIE.value
        if img_injured:
            state = State.CORPSE.value
    return state
