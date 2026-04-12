"""
    This file contains the implementations of various algorithms that can possibly be used
    to solve the Ricochet Robots game, including:
    - Breadth-First Search (BFS)
    - Depth-First Search (DFS)
    - Iterative Deepening Depth-First Search (IDDFS)
    - Greedy Best-First Search
    - Uniform Cost Search (UCS)
    - A* Search
    - Weighted A* Search
"""

from collections import deque
from game_state import GameState
from queue import PriorityQueue
from itertools import count

"""
    Breadth-First Search (BFS) implementation for solving the Ricochet Robots game.
    This algorithm explores the search space level by level, ensuring that the shortest path is found.
    Uses a queue to manage the state processing order and a set for the already visited states.
"""
def solve_bfs(env, start_state, max_nodes=5000000, max_depth=50):
    frontier = deque([(start_state, [])])
    
    explored = {start_state}
    nodes_expanded = 0

    while frontier:
        current_state, path = frontier.popleft()
        nodes_expanded += 1
        
        # Safety 1 against memory limit error
        if nodes_expanded >= max_nodes:
            print(f"BFS aborted: Node limit ({max_nodes}) reached.")
            return None, nodes_expanded

        # Safety 1 against memory limit error
        if len(path) >= max_depth:
            continue
        
        if env.is_goal(current_state):
            print(f"BFS Solution Found! Moves: {len(path)} | Nodes checked: {nodes_expanded}")
            return path, nodes_expanded
            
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
    return None, nodes_expanded

"""
    Depth-First Search (DFS) implementation for solving the Ricochet Robots game.
    This algorithm explores the search space by going as deep as possible before backtracking.
    Uses a stack to manage the state processing order and a set for the already visited states.
    DFS can returns long move sets since it goes deep until a goal state is found.
"""
def solve_dfs(env, start_state, max_nodes=5000000, max_depth=50):
    frontier = [(start_state, [])]
    
    explored = {start_state}
    nodes_expanded = 0

    while frontier:
        current_state, path = frontier.pop()
        nodes_expanded += 1

        # Safety 1 against memory limit error
        if nodes_expanded >= max_nodes:
            print(f"DFS aborted: Node limit ({max_nodes}) reached.")
            return None, nodes_expanded

        # Safety 2 against memory limit error
        if len(path) >= max_depth:
            continue

        if env.is_goal(current_state):
            print(f"DFS Solution Found! Moves: {len(path)} | Nodes: {nodes_expanded}")
            return path, nodes_expanded
            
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
                        
    print(f"No solution found within limits. Nodes: {nodes_expanded}")
    return None, nodes_expanded

"""
    Iterative Deepening Depth-First Search (IDDFS) implementation for solving the Ricochet Robots game.
    This algorithm combines the space efficiency of DFS with the optimality of BFS.
    This is to use the computational logic of the DFS but with iterative depth limits acting like a BFS.
"""
def solve_iterative_deepening(env, start_state, max_depth=50, max_nodes=5000000):
    total_nodes_expanded = 0
    
    def dls(current_state, path, depth_limit, explored):
        nonlocal total_nodes_expanded
        total_nodes_expanded += 1
        
        # Safety against memory limit error
        if total_nodes_expanded >= max_nodes:
            return "LIMIT_REACHED"
        
        if env.is_goal(current_state):
            return path
        if len(path) >= depth_limit:
            return None
        
        for i in range(len(current_state.robot_positions)):
            for direction in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                new_pos = env.get_destination(current_state, i, direction)
                if new_pos != current_state.robot_positions[i]:
                    new_positions = list(current_state.robot_positions)
                    new_positions[i] = new_pos
                    new_state = GameState(tuple(new_positions))
                    
                    if new_state not in explored:
                        explored.add(new_state)
                        result = dls(new_state, path + [(i, direction)], depth_limit, explored)
                        
                        if result == "LIMIT_REACHED":
                            return "LIMIT_REACHED"
                        if result is not None:
                            return result

                        explored.discard(new_state)

        return None

    for depth_limit in range(max_depth + 1):
        explored = {start_state}
        result = dls(start_state, [], depth_limit, explored)
        if result == "LIMIT_REACHED":
            print(f"IDDFS aborted: Reached node limit ({max_nodes})")
            return None, total_nodes_expanded
        
        if result is not None:
            print(f"IDDFS Solution Found! Moves: {len(result)} | Depth: {depth_limit}")
            return result, total_nodes_expanded
        
        print(f"No solution at depth {depth_limit}, increasing...")

    return None, total_nodes_expanded

"""
    Greedy Best-First Search implementation for solving the Ricochet Robots game.
    This algorithm goes through the seearch domain choosing the best option according to 
    a heuristic function that estimates the cost to reach the goal from a given state.
"""
def solve_greedy(env, start_state, max_nodes=5000000):
    frontier = PriorityQueue()
    counter = count()

    frontier.put((env.heuristic(start_state), next(counter), start_state, []))

    explored = set()
    nodes_expanded = 0

    while not frontier.empty():
        _, _, current_state, path = frontier.get()
        nodes_expanded += 1

        if nodes_expanded >= max_nodes:
            print(f"Greedy aborted: Exceeded {max_nodes} nodes (probably stuck).")
            break

        if current_state in explored:
            continue
        explored.add(current_state)

        if env.is_goal(current_state):
            print(f"Greedy Solution Found! Moves: {len(path)} | Nodes checked: {nodes_expanded}")
            return path, nodes_expanded

        for i in range(len(current_state.robot_positions)):
            for direction in [(-1,0), (1,0), (0,-1), (0,1)]:
                new_pos = env.get_destination(current_state, i, direction)

                if new_pos != current_state.robot_positions[i]:
                    new_positions = list(current_state.robot_positions)
                    new_positions[i] = new_pos
                    new_state = GameState(tuple(new_positions))

                    if new_state not in explored:
                        frontier.put((
                            env.heuristic(new_state),
                            next(counter), 
                            new_state,
                            path + [(i, direction)]
                        ))

    return None, nodes_expanded

"""
    Uniform Cost Search (UCS) implementation for solving the Ricochet Robots game.
    This algorithm explores the search space by always expanding the node with the lowest path cost.
"""
def solve_uniform_cost(env, start_state, max_nodes=5000000):
    frontier = PriorityQueue()
    counter = count()

    frontier.put((0, next(counter), start_state, []))

    explored_costs = {}
    nodes_expanded = 0

    while not frontier.empty():
        g_cost, _, current_state, path = frontier.get()
        nodes_expanded += 1

        if nodes_expanded >= max_nodes:
            print(f"UCS aborted: Exceeded {max_nodes} nodes.")
            return None, nodes_expanded

        if current_state in explored_costs and explored_costs[current_state] <= g_cost:
            continue
        explored_costs[current_state] = g_cost

        if env.is_goal(current_state):
            print(f"UCS Solution Found! Moves: {len(path)} | Nodes checked: {nodes_expanded}")
            return path, nodes_expanded

        for i in range(len(current_state.robot_positions)):
            for direction in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                new_pos = env.get_destination(current_state, i, direction)

                if new_pos != current_state.robot_positions[i]:
                    new_positions = list(current_state.robot_positions)
                    new_positions[i] = new_pos
                    new_state = GameState(tuple(new_positions))

                    new_g_cost = g_cost + 1

                    if new_state not in explored_costs or new_g_cost < explored_costs[new_state]:
                        frontier.put((
                            new_g_cost,
                            next(counter),
                            new_state,
                            path + [(i, direction)]
                        ))

    return None, nodes_expanded

"""
    A* Search implementation for solving the Ricochet Robots game.
    This algorithm combines the path cost from the start node to the current node (g(n))
    with a heuristic estimate of the cost from the current node to the goal (h(n)).
    The node with the lowest f(n) = g(n) + h(n) is expanded first.
"""
def solve_astar(env, start_state, max_nodes=5000000):
    frontier = PriorityQueue()
    counter = count()

    initial_h = env.heuristic(start_state)
    frontier.put((initial_h, next(counter), start_state, []))

    explored_costs = {}
    nodes_expanded = 0

    while not frontier.empty():
        f_cost, _, current_state, path = frontier.get()
        nodes_expanded += 1

        if nodes_expanded >= max_nodes:
            print(f"A* aborted: Exceeded {max_nodes} nodes.")
            return None, nodes_expanded

        g_cost = len(path)

        if current_state in explored_costs and explored_costs[current_state] <= g_cost:
            continue
        explored_costs[current_state] = g_cost

        if env.is_goal(current_state):
            print(f"A* Solution Found! Moves: {len(path)} | Nodes checked: {nodes_expanded}")
            return path, nodes_expanded

        for i in range(len(current_state.robot_positions)):
            for direction in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                new_pos = env.get_destination(current_state, i, direction)

                if new_pos != current_state.robot_positions[i]:
                    new_positions = list(current_state.robot_positions)
                    new_positions[i] = new_pos
                    new_state = GameState(tuple(new_positions))

                    new_g_cost = g_cost + 1

                    if new_state not in explored_costs or new_g_cost < explored_costs[new_state]:
                        h_cost = env.heuristic(new_state)
                        new_f_cost = new_g_cost + h_cost
                        
                        frontier.put((
                            new_f_cost,
                            next(counter), 
                            new_state,
                            path + [(i, direction)]
                        ))

    return None, nodes_expanded

"""
    Weighted A* Search implementation for solving the Ricochet Robots game.
    This uses the same logic as the normal A* implementation but used a weighted heuristic.
    The weight allows us to control the influence of the heuristic on the search process.
"""
def solve_weighted_astar(env, start_state, weight=1.5, max_nodes=5000000):
    frontier = PriorityQueue()
    counter = count()

    initial_h = env.heuristic(start_state)
    frontier.put((initial_h * weight, next(counter), start_state, []))

    explored_costs = {}
    nodes_expanded = 0

    while not frontier.empty():
        f_cost, _, current_state, path = frontier.get()
        nodes_expanded += 1

        if nodes_expanded >= max_nodes:
            print(f"Weighted A* (W={weight}) aborted: Exceeded {max_nodes} nodes.")
            return None, nodes_expanded

        g_cost = len(path)

        if current_state in explored_costs and explored_costs[current_state] <= g_cost:
            continue
        explored_costs[current_state] = g_cost

        if env.is_goal(current_state):
            print(f"Weighted A* (W={weight}) Solution Found! Moves: {len(path)} | Nodes checked: {nodes_expanded}")
            return path, nodes_expanded

        for i in range(len(current_state.robot_positions)):
            for direction in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                new_pos = env.get_destination(current_state, i, direction)

                if new_pos != current_state.robot_positions[i]:
                    new_positions = list(current_state.robot_positions)
                    new_positions[i] = new_pos
                    new_state = GameState(tuple(new_positions))

                    new_g_cost = g_cost + 1

                    if new_state not in explored_costs or new_g_cost < explored_costs[new_state]:
                        h_cost = env.heuristic(new_state)
                        new_f_cost = new_g_cost + (weight * h_cost)
                        
                        frontier.put((
                            new_f_cost,
                            next(counter), 
                            new_state,
                            path + [(i, direction)]
                        ))

    return None, nodes_expanded