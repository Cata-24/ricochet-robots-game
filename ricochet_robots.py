import random
from game_state import GameState
from collections import deque

N_WALLS = 0.3
SCRAMBLE_DEPTH_MIN = 200
SCRAMBLE_DEPTH_MAX = 5000
TARGET_ANY_CHANCE = 0.15

"""
    This class contains the core logic for the Ricochet Robots game, including:
    - Board generation (random or from config)
    - Move generation and state transitions
    - Heuristic precomputation for A* search
    - Goal state checking
"""
class RicochetRobots:
    
    """
        Initializes the game board with the given size and configuration.
        If no configuration is provided, a random board is generated.
        The board is composed by walls, robot starting positions, and target(s).
    """
    def __init__(self, board_size=16, config=None):
        self.size = board_size
        self.colors = ['red', 'blue', 'green', 'orange']
        self.targets = []
        self.walls = set()
        
        self.current_config = config
        
        if config:
            self.start_state = self.load_from_config(config)
        else:
            self.start_state = self.setup_random_board()
            
        self.precompute_heuristic()
    
    """
        Loads the game state given an already defined configuration.
        This is pre-given from JSON files in the levels/ folder.
    """
    def load_from_config(self, config):
        self.size = config.get('size', 16)
        self.targets = []
        for target in config.get('targets', []):
            self.targets.append({
                'color': target['color'],
                'pos': tuple(target['pos'])
            })
        
        self.walls = set()
        for w in config.get('walls', []):
            self.walls.add(((w[0][0], w[0][1]), (w[1][0], w[1][1])))
            
        positions = tuple((r[0], r[1]) for r in config.get('robot_positions', []))
        return GameState(positions)
    
    """
        Initialization step when no pre-configuration is given.
        Randomly generates walls, robot starting positions, and targets.
    """
    def setup_random_board(self):
        self.walls = set()
        
        total_cells = self.size * self.size
        num_wall_structures = int((total_cells * N_WALLS) / 1.5)
        for _ in range(num_wall_structures):
            y = random.randint(1, self.size - 2)
            x = random.randint(1, self.size - 2)
            
            dy = random.choice([-1, 1])
            dx = random.choice([-1, 1])
            
            # L adds both an horizontal and vertical wall in that position
            wall_type = random.choice(['vertical', 'horizontal', 'L'])
            
            if wall_type in ['vertical', 'L']:
                self.walls.add(((y, x), (y + dy, x)))
                self.walls.add(((y + dy, x), (y, x)))
                
            if wall_type in ['horizontal', 'L']:
                self.walls.add(((y, x), (y, x + dx)))
                self.walls.add(((y, x + dx), (y, x)))

        all_coords = [(y, x) for y in range(self.size) for x in range(self.size)]
        robot_positions = random.sample(all_coords, 4)
        start_state = GameState(tuple(robot_positions))
        
        current_state = start_state
        visited = {current_state}
        scramble_depth = random.randrange(SCRAMBLE_DEPTH_MIN, SCRAMBLE_DEPTH_MAX)
        
        # Take the start_state and make random moves scramble_depth times
        for _ in range(scramble_depth):
            successors = self.get_successors(current_state)
            unvisited = [s for s in successors if s not in visited]
            
            if not unvisited:
                break
                
            current_state = random.choice(unvisited)
            visited.add(current_state)

        # Way to reduce the chance of targets being on the borders (makes the game too easy for real players)
        internal_indices = []
        edge_indices = []
        for i in range(4):
            y, x = current_state.robot_positions[i]
            if 0 < y < self.size - 1 and 0 < x < self.size - 1:
                internal_indices.append(i)
            else:
                edge_indices.append(i)

        num_targets = random.choices([4, 3, 2, 1], weights=[40, 30, 20, 10], k=1)[0]
        
        internal_count = min(num_targets, len(internal_indices))
        edge_count = num_targets - internal_count
        
        target_indices = random.sample(internal_indices, internal_count)
        if edge_count > 0:
            target_indices.extend(random.sample(edge_indices, edge_count))
        
        self.targets = []
        for i in target_indices:
            target_pos = current_state.robot_positions[i]
            target_color = 'any' if random.random() < TARGET_ANY_CHANCE else self.colors[i] 
            self.targets.append({'color': target_color, 'pos': target_pos})

        return start_state
    
    """
        Retrieves the new position of a given robot when moving in a given sirection.
        The new position will reflect the open space the robot had to move.
        This is computed by searching for the first obstacle in that direction.
    """
    def get_destination(self, state, robot_index, direction):
        y, x = state.robot_positions[robot_index]
        dy, dx = direction
        
        # Move one step at a time until the robot hits something
        while True:
            next_y = y + dy
            next_x = x + dx
            
            if not (0 <= next_y < self.size and 0 <= next_x < self.size):
                break
            if ((y, x), (next_y, next_x)) in self.walls:
                break
            if (next_y, next_x) in state.robot_positions:
                break
            
            y = next_y
            x = next_x
        return (y, x)
    
    """
        Retieves all possible successor states given a starting state.
        Computes the possible moves for each of the robots and returns the resulting states.
    """
    def get_successors(self, state):
        successors = []
        for i in range(len(state.robot_positions)):
            for direction in [(-1,0), (1,0), (0,-1), (0,1)]:
                new_pos = self.get_destination(state, i, direction)
                if new_pos != state.robot_positions[i]:
                    pos_list = list(state.robot_positions)
                    pos_list[i] = new_pos
                    successors.append(GameState(tuple(pos_list)))
        return successors

    """
        Check function to determine if a given state is a winning state.
        A state is a winning state if all targets are satisfied, meaning:
        - For a specific color target, the corresponding robot is on that position.
        - For an 'any' color target, any robot is on that position.
    """
    def is_goal(self, state):
        for target in self.targets:
            t_pos = target['pos']
            if target['color'] == 'any':
                if t_pos not in state.robot_positions: return False
            else:
                idx = self.colors.index(target['color'])
                if state.robot_positions[idx] != t_pos: return False
        return True

    """
        Precompute the heuristic distance maps for each target.
    """
    def precompute_heuristic(self):
        self.all_distance_maps = {}
        for target in self.targets:
            t_pos = target['pos']
            if t_pos not in self.all_distance_maps:
                self.all_distance_maps[t_pos] = self.generate_single_dist_map(t_pos)

    # Compute the distance from a position to the target in moves (assuming the robot is the only one on the board)
    def generate_single_dist_map(self, goal):
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        dist = {}
        queue = deque()

        dist[goal] = 0
        queue.append(goal)

        while queue:
            y, x = queue.popleft()

            for dy, dx in directions:
                forward_y = y + dy
                forward_x = x + dx
                
                is_blocked = (not (0 <= forward_y < self.size and 0 <= forward_x < self.size) or (((y, x), (forward_y, forward_x)) in self.walls))

                if is_blocked:
                    back_y, back_x = y, x
                    
                    while True:
                        next_back_y = back_y - dy
                        next_back_x = back_x - dx
                        
                        if not (0 <= next_back_y < self.size and 0 <= next_back_x < self.size):
                            break
                        if (((back_y, back_x), (next_back_y, next_back_x)) in self.walls):
                            break
                            
                        back_y, back_x = next_back_y, next_back_x
                        
                        if (back_y, back_x) not in dist:
                            dist[(back_y, back_x)] = dist[(y, x)] + 1
                            queue.append((back_y, back_x))

        return dist

    # Method to check if a position has any wall in one of its square edges
    # For targets' position, this checks if its possible for a robot to reach it without any helper robot
    def has_stopping_walls(self, pos):
        y, x = pos
        
        has_horizontal_wall = (
            ((y, x), (y, x+1)) in self.walls or
            ((y, x), (y, x-1)) in self.walls or
            x == 0 or x == self.size - 1
        )
        
        has_vertical_wall = (
            ((y, x), (y+1, x)) in self.walls or
            ((y, x), (y-1, x)) in self.walls or
            y == 0 or y == self.size - 1
        )
        
        return has_horizontal_wall and has_vertical_wall

    # Heuristic that computes the minimum moves required for each robot to reach its specific target
    # Lower total_h means that a state is closer to the winning state in moves needed to reach it.
    def heuristic(self, state):
        total_h = 0
        
        for target in self.targets:
            t_pos = target['pos']
            t_color = target['color']
            dist_map = self.all_distance_maps[t_pos]
            
            if t_color == 'any':
                cost = min(dist_map.get(p, 9999) for p in state.robot_positions)
            else:
                idx = self.colors.index(t_color)
                r_pos = state.robot_positions[idx]
                cost = dist_map.get(r_pos, 9999)
                
            if 0 < cost < 9999:
                if not self.has_stopping_walls(t_pos):
                    cost += 1 # To reach that target the robot will need a helper robot, so at least one additional move
                    
            total_h += cost
            
        return total_h
    
    # Single Robot Heuristic: Doesn't consider that some levels require using robots as obstacles
    def heuristic_basic(self, state):
        total_h = 0
        
        for target in self.targets:
            t_pos = target['pos']
            t_color = target['color']
            dist_map = self.all_distance_maps[t_pos]
            
            if t_color == 'any':
                cost = min(dist_map.get(p, 9999) for p in state.robot_positions)
            else:
                idx = self.colors.index(t_color)
                r_pos = state.robot_positions[idx]
                cost = dist_map.get(r_pos, 9999)
                    
            total_h += cost
            
        return total_h