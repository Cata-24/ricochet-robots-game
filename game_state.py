"""
    This class represents a possible state of the game.
    It is used to store the positions of the robots in a way that can be easily compared.
    It is used as a key in the visited set to avoid revisiting the same state multiple times during the search algorithms.
"""
class GameState:
    def __init__(self, robot_positions):
        self.robot_positions = robot_positions 

    def __hash__(self):
        return hash(self.robot_positions)

    def __eq__(self, other):
        return isinstance(other, GameState) and self.robot_positions == other.robot_positions