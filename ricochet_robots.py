import random
from game_state import GameState

N_WALLS = 25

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
        all_coords = [(y, x) for y in range(self.size) for x in range(self.size)]
        robot_positions = random.sample(all_coords, 4)
        
        start_state = GameState(tuple(robot_positions))
        
        num_targets = random.randint(1, 4)
        
        available_target_types = self.colors + ['any']
        selected_target_colors = random.sample(available_target_types, num_targets)
        
        valid_target_coords = [pos for pos in all_coords if pos not in robot_positions]
        target_positions = random.sample(valid_target_coords, num_targets)
        
        self.targets = [
            {'color': color, 'pos': pos} 
            for color, pos in zip(selected_target_colors, target_positions)
        ]
        
        self.walls = set()
        for _ in range(N_WALLS):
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