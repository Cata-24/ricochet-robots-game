import time
import tracemalloc
import csv
from ricochet_robots import RicochetRobots
import algorithms

TARGET_EASY = 10
EASY_LEVEL_MAX_MOVES = 8
TARGET_HARD = 10
HARD_LEVEL_MIN_MOVES = 14
BOARD_SIZE = 16
ALGORITHMS = ['BFS', 'DFS', "Iterative Deepening", 'Greedy', "Uniform Cost", "A* (Multi)", 'A* (Basic)', "WA* (W=1.5)", "WA* (W=2.0)"]
OUTPUT_FILE = 'search_benchmarks.csv'
MAX_NODES_LIMIT = 500000
MAX_DEPTH_LIMIT = 25

def run_benchmarks():
    results = []
    levels_to_test = []
    
    print("Pre-generating and categorizing levels")
    
    easy_count = 0
    hard_count = 0
    
    while easy_count < TARGET_EASY or hard_count < TARGET_HARD:
        env = RicochetRobots(board_size=BOARD_SIZE)
        path, _ = algorithms.solve_astar(env, env.start_state, max_nodes=MAX_NODES_LIMIT)
        
        if path is None:
            continue
            
        path_len = len(path)
        
        if path_len <= EASY_LEVEL_MAX_MOVES and easy_count < TARGET_EASY:
            levels_to_test.append((env, "Easy", path_len))
            easy_count += 1
            print(f"Found Easy Level {easy_count}/{TARGET_EASY} (Length: {path_len})")
        elif path_len >= HARD_LEVEL_MIN_MOVES and hard_count < TARGET_HARD:
            levels_to_test.append((env, "Hard", path_len))
            hard_count += 1
            print(f"Found Hard Level {hard_count}/{TARGET_HARD} (Length: {path_len})")

    for level_idx, (env, difficulty, optimal_length) in enumerate(levels_to_test):
        print(f"\n--- Testing Level {level_idx + 1}/{len(levels_to_test)} [{difficulty}] ---")
        
        for algo_name in ALGORITHMS:
            print(f"Running {algo_name}")
            
            tracemalloc.start()
            start_time = time.perf_counter()

            path = None
            nodes = 0

            if algo_name == 'BFS':
                path, nodes = algorithms.solve_bfs(env, env.start_state, max_nodes=MAX_NODES_LIMIT, max_depth=MAX_DEPTH_LIMIT)
            elif algo_name == 'DFS':
                path, nodes = algorithms.solve_dfs(env, env.start_state, max_nodes=MAX_NODES_LIMIT, max_depth=MAX_DEPTH_LIMIT)
            elif algo_name == 'Iterative Deepening':
                path, nodes = algorithms.solve_iterative_deepening(env, env.start_state, max_nodes=MAX_NODES_LIMIT, max_depth=MAX_DEPTH_LIMIT)
            elif algo_name == 'Greedy':
                path, nodes = algorithms.solve_greedy(env, env.start_state, max_nodes=MAX_NODES_LIMIT)
            elif algo_name == 'Uniform Cost':
                path, nodes = algorithms.solve_uniform_cost(env, env.start_state, max_nodes=MAX_NODES_LIMIT)
            elif algo_name == 'A* (Multi)':
                path, nodes = algorithms.solve_astar(env, env.start_state, max_nodes=MAX_NODES_LIMIT)
            elif algo_name == 'A* (Basic)':
                original_heuristic = env.heuristic
                env.heuristic = env.heuristic_basic
                path, nodes = algorithms.solve_astar(env, env.start_state, max_nodes=MAX_NODES_LIMIT)
                env.heuristic = original_heuristic
            elif algo_name == 'WA* (W=1.5)':
                path, nodes = algorithms.solve_weighted_astar(env, env.start_state, weight=1.5, max_nodes=MAX_NODES_LIMIT)
            elif algo_name == 'WA* (W=2.0)':
                path, nodes = algorithms.solve_weighted_astar(env, env.start_state, weight=2.0, max_nodes=MAX_NODES_LIMIT)
                
            end_time = time.perf_counter()
            _, peak_mem = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            
            exec_time_ms = (end_time - start_time) * 1000
            peak_mem_mb = peak_mem / (1024 * 1024)
            path_length = len(path) if path else -1
            
            was_aborted = (path is None and nodes >= MAX_NODES_LIMIT)
            
            results.append({
                'Level': level_idx + 1,
                'Difficulty': difficulty,
                'Optimal Length': optimal_length,
                'Algorithm': algo_name,
                'Status': 'ABORTED' if was_aborted else ('SUCCESS' if path else 'UNSOLVABLE'),
                'Path Length': path_length,
                'Nodes Expanded': nodes,
                'Time (ms)': round(exec_time_ms, 2),
                'Peak Memory (MB)': round(peak_mem_mb, 4)
            })

    print(f"\nExporting results to {OUTPUT_FILE}...")
    with open(OUTPUT_FILE, mode='w', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)
        
    print("Benchmarking complete!")

if __name__ == "__main__":
    run_benchmarks()