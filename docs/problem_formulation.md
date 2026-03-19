
## As a Search Problem

**State Representation** is the group of states of the problem and those that are reachable from those states, in this case it can be defined by:
- **Matrix** (16x16 in our case) that represents the grid of possible positions for the "players"
- **Walls** that are represented as an obstacle between two cells of the matrix grid
- **Robots** are the players that are controlable during the game, there are 4 in total
- **Targets** are spots that correspond to the place that its respective color should ocupy to finish the game when all targets are correctly occupied

**Initial State** is the state(s) in which the game begins, in this case any state is an initial state if and only if there is no target that is occupied by a single robot, asside from that, any grid configuration may be an initial state

**Objective Test** only returns true for a state in which the targets that were generated when starting up the board are occupied by the *robot* that has a corresponding color with it. That is, a game with a two targets, one *yellow* and the other *blue*, the game is in a **End State** when the blue target has the blue robot on top and the red has the red robot.

**Operators** can be simplified into **4 possible movements** by any of the robots:

| Operator Name | Rquirements               | Resulting State                        | Cost |
| ------------- | ------------------------- | -------------------------------------- | ---- |
| RobotUp       | *isPossible*(Robot.y + 1) | Robot.y = max(y') where isPossible(y') | 1    |
| RobotDown     | *isPossible*(Robot.y - 1) | Robot.y = min(y') where isPossible(y') | 1    |
| RobotRight    | *isPossible*(Robot.x + 1) | Robot.x = max(x') where isPossible(x') | 1    |
| RobotLeft     | *isPossible*(Robot.x - 1) | Robot.x = min(x') where isPossible(x') | 1    |
**Note:** *isPossible()* verifies if that position is not blocked by an obstacle, occupied by other robot or out of bounds

**Heuristics** and **Evaluation Functions** use the game context to evaluate a state and atribue a value to it:
- **Robot position** is to choose the movement direction based on the robots position on the grid and its target location, that is, if the **target.x > robot.x** then **RobotRight()** 
- **Sub-goals** is to aim to an objective state that will easily lead to the main goal. Use *sub-goals* to reach the main objective state.