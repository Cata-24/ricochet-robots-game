import time
import tracemalloc
import csv
from ricochet_robots import RicochetRobots
import algorithms

NUM_LEVELS = 30
BOARD_SIZE = 16
ALGORITHMS = ['BFS', 'DFS', "Iterative Deepening", 'Greedy', "Uniform Cost", 'A*']#, "Weighted A*"]
OUTPUT_FILE = 'search_benchmarks.csv'
MAX_NODES_LIMIT = 500000
MAX_DEPTH_LIMIT = 25

def run_benchmarks():
    results = []
    
    print(f"Generating {NUM_LEVELS} levels for benchmarking")
    levels = [RicochetRobots(board_size=BOARD_SIZE) for _ in range(NUM_LEVELS)]
    
    for level_idx, env in enumerate(levels):
        print(f"\n--- Testing Level {level_idx + 1}/{NUM_LEVELS} ---")
        
        for algo_name in ALGORITHMS:
            print(f"Running {algo_name}...")
            
            tracemalloc.start()
            start_time = time.perf_counter()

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
            elif algo_name == 'A*':
                path, nodes = algorithms.solve_astar(env, env.start_state, max_nodes=MAX_NODES_LIMIT)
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