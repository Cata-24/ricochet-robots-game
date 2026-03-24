class GameState:
    def __init__(self, robot_positions):
        self.robot_positions = robot_positions 

    def __hash__(self):
        return hash(self.robot_positions)

    def __eq__(self, other):
        return isinstance(other, GameState) and self.robot_positions == other.robot_positions