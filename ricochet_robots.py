import random
from game_state import GameState

N_WALLS = 0.3
SCRAMBLE_DEPTH_MIN = 200
SCRAMBLE_DEPTH_MAX = 5000
TARGET_ANY_CHANCE = 0.25

class RicochetRobots:
    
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
    
    def setup_random_board(self):
        self.walls = set()
        
        total_cells = self.size * self.size
        num_wall_structures = int((total_cells * N_WALLS) / 1.5)
        for _ in range(num_wall_structures):
            y = random.randint(1, self.size - 2)
            x = random.randint(1, self.size - 2)
            
            dy = random.choice([-1, 1])
            dx = random.choice([-1, 1])
            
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
        
        for _ in range(scramble_depth):
            successors = self.get_successors(current_state)
            unvisited = [s for s in successors if s not in visited]
            
            if not unvisited:
                break
                
            current_state = random.choice(unvisited)
            visited.add(current_state)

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
        
    def get_destination(self, state, robot_index, direction):
        y, x = state.robot_positions[robot_index]
        dy, dx = direction
        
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

    def is_goal(self, state):
        for target in self.targets:
            t_pos = target['pos']
            if target['color'] == 'any':
                if t_pos not in state.robot_positions: return False
            else:
                idx = self.colors.index(target['color'])
                if state.robot_positions[idx] != t_pos: return False
        return True