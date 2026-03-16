import random

N_WALLS = 25

class RicochetRobots:
    
    def __init__(self, board_size=16):
        self.size = board_size
        self.robots = {}
        self.targets = []
        self.walls = set()
        
        self.setup_random_board()
    
    def setup_random_board(self):
        colors = ['red', 'blue', 'green', 'orange']
        all_coords = [(y, x) for y in range(self.size) for x in range(self.size)]
        robot_positions = random.sample(all_coords, 4)
        self.robots = {color: pos for color, pos in zip(colors, robot_positions)}
        
        num_targets = random.randint(1, 4)
        
        available_target_types = colors + ['any']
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

    def check_win(self):
        for target in self.targets:
            t_color = target['color']
            t_pos = target['pos']
            
            if t_color == 'any':
                if t_pos not in self.robots.values():
                    return False
            else:
                if self.robots[t_color] != t_pos:
                    return False
        
        return True
        
    def get_destination(self, y, x, direction):
        dy, dx = direction
        curr_y, curr_x = y, x
        
        while True:
            next_y, next_x = curr_y + dy, curr_x + dx
            
            if not (0 <= next_y < self.size and 0 <= next_x < self.size):
                break
            if ((curr_y, curr_x), (next_y, next_x)) in self.walls:
                break
            if (next_y, next_x) in self.robots.values():
                break
                
            curr_y, curr_x = next_y, next_x
            
        return (curr_y, curr_x)

    def move_robot(self, color, direction):
        y, x = self.robots[color]
        self.robots[color] = self.get_destination(y, x, direction)

    def get_all_destinations(self, color):
        y, x = self.robots[color]
        destinations = []
        for direction in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            dest = self.get_destination(y, x, direction)
            if dest != (y, x):
                destinations.append(dest)
        return destinations

    