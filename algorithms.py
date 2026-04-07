from collections import deque
from game_state import GameState


def solve_bfs(env, start_state):
    frontier = deque([(start_state, [])])
    
    explored = {start_state}
    nodes_expanded = 0

    while frontier:
        current_state, path = frontier.popleft()
        nodes_expanded += 1
        
        if env.is_goal(current_state):
            print(f"BFS Solution Found! Moves: {len(path)} | Nodes checked: {nodes_expanded}")
            return path
            
        for i in range(len(current_state.robot_positions)):
            for direction in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                new_pos = env.get_destination(current_state, i, direction)
                
                if new_pos != current_state.robot_positions[i]:
                    new_positions = list(current_state.robot_positions)
                    new_positions[i] = new_pos
                    
                    new_state = GameState(tuple(new_positions))
                    
                    if new_state not in explored:
                        explored.add(new_state)
                        frontier.append((new_state, path + [(i, direction)]))
                        
    print(f"No solution exists. Nodes checked: {nodes_expanded}")
    return None