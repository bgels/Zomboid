import random
import pandas as pd
from gameplay.humanoid import Humanoid
from gameplay.enums import State
import os


class DataParser(object):
    """
    Parses the input data photos and assigns their file locations to a dictionary for later access.
    Manages the pool of humanoids to be presented to the player.
    """

    def __init__(self, data_fp, metadata_fn = "consolidated_metadata.csv"):
        """
        Initializes the DataParser.

        Args:
            data_fp (str): Location of the folder in which the metadata CSV file is located.
            metadata_fn (str): Name of the metadata CSV file.
        """
        metadata_fp = os.path.join(data_fp, metadata_fn)
        self.fp = data_fp
        self.df = pd.read_csv(metadata_fp)
        self.unvisited = self.df.index.to_list() # List of indices of humanoids not yet presented
        self.visited = [] # List of indices of humanoids already presented

    def reset(self):
        """
        Resets the lists of visited and unvisited humanoids, making all humanoids
        available again for a new game day.
        """
        self.unvisited = self.df.index.to_list()
        self.visited = []
        print("DataParser: Humanoid lists reset (all humanoids available again).")

    # for ui integration
    def reset_day_data(self):
        """
        Public method called by the UI to reset the DataParser for a new game day.
        It delegates to the internal 'reset' method to make all humanoids available again.
        """
        self.reset()
        
    def get_random(self):
        """
        Gets and returns a random humanoid object (without replacement) from the unvisited pool.
        """
        if len(self.unvisited) == 0:
            raise ValueError("No humanoids remain in the unvisited pool for this day.")
        
        index = random.choice(self.unvisited) # Select a random index
        self.unvisited.remove(index) # Remove it from unvisited
        self.visited.append(index) # Add it to visited

        datarow = self.df.iloc[index] # Get the data for the selected humanoid

        state = datarow_to_state(datarow) # Determine the humanoid's state

        humanoid = Humanoid(fp=datarow['Filename'],
                            state=state)
        return humanoid


# helper funcation so it stays outside
def datarow_to_state(datarow):
    """
    Takes in a row of a pandas dataframe and returns the class of the humanoid.

    Args:
        datarow (pd.Series): A row of the metadata dataframe.

    Returns:
        str: The state of the humanoid (e.g., 'healthy', 'injured', 'zombie', 'corpse').
    """
    img_class = datarow['Class']
    img_injured = datarow['Injured']
    
    if img_class == 'Default':
        state = State.HEALTHY.value
        if img_injured:
            state = State.INJURED.value
    else: # Assuming 'Zombie' or similar for non-Default
        state = State.ZOMBIE.value
        if img_injured:
            state = State.CORPSE.value
    return state
