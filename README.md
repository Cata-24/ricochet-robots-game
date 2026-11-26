# Ricochet Robots AI Solver and Visualizer

A Python implementation of the board game Ricochet Robots, featuring a custom game engine, an interactive Pygame graphical interface, and a benchmarking suite to evaluate classical Artificial Intelligence search algorithms.

## Overview

Ricochet Robots is a puzzle game played on a grid with obstacles (walls). Robots move in straight lines horizontally or vertically and cannot stop until they hit an obstacle or another robot. The objective is to navigate one or more robots to target destinations in the minimum number of moves.

This project models the game as a state-space search problem, implements multiple uninformed and informed pathfinding algorithms, and includes tools to profile algorithm performance across execution time, memory usage, and node expansions.

## Features

- Interactive Graphical Interface: Built with Pygame, supporting manual play, move highlighting, move counters, and real-time path visualization.
- Asynchronous AI Solver: Search algorithms run on a background worker thread (`threading.Thread`) to keep the interface responsive and display a loading indicator during long calculations.
- Comprehensive Search Algorithms: Implements uninformed, greedy, and optimal search algorithms with safety limits against state explosion.
- Custom Heuristic Function: Uses a precomputed reverse-BFS distance map combined with a stopping-wall check that accounts for multi-robot dependencies.
- Step-by-Step Hint System: Allows players to request the next optimal move without executing the full solution.
- Level Loader: Load custom boards from JSON configurations via a native file dialog.
- Benchmarking and Profiling Suite: Automates testing across procedurally generated easy and hard boards, tracking execution time, peak memory usage, and nodes expanded.
- Data Visualization: Generates comparative charts and summary tables comparing algorithm efficiency.

## Implemented Algorithms

The solver implements the following algorithms in `algorithms.py`:

| Algorithm | Category | Completeness | Optimality | Frontier Data Structure |
|---|---|---|---|---|
| Breadth-First Search (BFS) | Uninformed | Yes | Yes (unit cost) | `collections.deque` |
| Depth-First Search (DFS) | Uninformed | No (finite depth) | No | List (Stack) |
| Iterative Deepening DFS (IDDFS) | Uninformed | Yes | Yes (unit cost) | Recursion with depth limits |
| Uniform Cost Search (UCS) | Uninformed | Yes | Yes | `queue.PriorityQueue` |
| Greedy Best-First Search | Informed | No | No | `queue.PriorityQueue` |
| A* Search | Informed | Yes | Yes (admissible heuristic) | `queue.PriorityQueue` |
| Weighted A* (WA*) | Informed | Yes | Sub-optimal (bounded) | `queue.PriorityQueue` |

### Heuristic Design

Ricochet Robots presents a challenging state space because robots often cannot stop on a target directly without using another robot as a temporary wall.

The heuristic implemented in `ricochet_robots.py` uses two components:
1. Precomputed Distance Map: A reverse Breadth-First Search runs once from each target tile, computing the minimum number of sliding moves needed to reach that target on an empty board.
2. Obstacle Penalty (`has_stopping_walls`): The heuristic checks whether the target has adjacent walls on both axes. If a target lacks stopping walls, a lone robot cannot land on it without a companion robot blocking its path. In this scenario, the heuristic adds an additional move cost to maintain an admissible yet more informed estimate.
3. Multi-Target and Wildcard Support: Handles specific colored targets as well as wildcard targets that any robot can satisfy.

## Technologies Used

- Python 3: Core programming language.
- Pygame: 2D graphics rendering, event loop handling, and user interaction.
- Tkinter: Integrated file dialog (`filedialog`) for loading level configuration files.
- Pandas: Data manipulation and aggregation of benchmark metrics.
- Matplotlib and Seaborn: Chart generation for benchmark analysis (`plot_benchmarks.py`).
- Standard Library Modules:
  - `threading`: Background execution of search algorithms to avoid blocking the main rendering loop.
  - `tracemalloc`: Profiling peak RAM consumption per algorithm run.
  - `time`: High-precision timing via `perf_counter`.
  - `collections.deque` and `queue.PriorityQueue`: State storage for search frontiers.
  - `json`: Parsing custom level structures.
  - `csv`: Logging structured benchmark results.

## Project Structure

```
├── algorithms.py          # Implementations of all search algorithms
├── game_state.py          # State representation and hash functions
├── ricochet_robots.py     # Core game logic, board generation, and heuristic computation
├── game_visualizer.py     # Pygame GUI, user input, and solution animations
├── benchmark.py           # Automated test harness for algorithm profiling
├── plot_benchmarks.py     # Script to generate comparison plots from benchmark CSV
├── search_benchmarks.csv  # Output data from benchmark runs
├── benchmark_results.png  # Generated performance visualization chart
├── levels/                # JSON-formatted level configuration files
│   ├── level_1.json
│   └── level_2.json
└── docs/                  # Problem formulation and documentation
```

## Getting Started

### Prerequisites

- Python 3.8 or higher
- `pip` package manager

### Installation

Clone the repository and install the dependencies:

```bash
git clone https://github.com/ceraizi/ia-proj1.git
cd ia-proj1
pip install pygame pandas matplotlib seaborn
```

Note: `tkinter` is included with standard Python installations on Windows and macOS. On Linux distributions (e.g., Ubuntu/Debian), install it via:

```bash
sudo apt-get install python3-tk
```

## How to Run

### 1. Graphical Interface (Interactive Play & Visualization)

To launch the visualizer:

```bash
python game_visualizer.py
```

#### Controls and UI

- Select Robot: Left-click on any robot.
- Move: Use the Arrow Keys (Up, Down, Left, Right). The robot slides until hitting a wall or another robot.
- Algorithm Selector: Click the algorithm dropdown button in the top menu to cycle between available algorithms.
- SOLVE: Runs the selected algorithm in a background thread and animates the solution step by step.
- HINT: Computes the next optimal move and executes only that step.
- LOAD: Opens a file dialog to load a level configuration file from the `levels/` directory.
- RESET / R: Resets the board to its starting configuration.
- ESC: Exits the game.

### 2. Running Benchmarks

To evaluate all algorithms on procedurally generated easy and hard boards:

```bash
python benchmark.py
```

This runs each algorithm against the test suite, records metrics, and saves the output to `search_benchmarks.csv`. Metrics recorded include:
- Status: `SUCCESS`, `ABORTED` (exceeded node limit), or `UNSOLVABLE`.
- Path Length: Number of moves in the found path.
- Nodes Expanded: Total states evaluated during the search.
- Time (ms): Total execution time in milliseconds.
- Peak Memory (MB): Maximum memory consumed during search execution.

### 3. Plotting Benchmark Results

To process `search_benchmarks.csv` and generate comparative performance graphs:

```bash
python plot_benchmarks.py
```

This outputs `benchmark_results.png` containing four subplots:
- Success Rate (% of levels solved within node limits)
- Average Execution Time (ms)
- Average Nodes Expanded
- Peak Memory Usage (MB)

## Custom Level Configuration

Custom levels can be defined in JSON and placed in the `levels/` directory:

```json
{
  "size": 16,
  "robot_positions": [[0, 0], [15, 15], [0, 15], [15, 0]],
  "targets": [
    {"color": "green", "pos": [0, 1]}
  ],
  "walls": [
    [[0, 0], [0, 1]],
    [[0, 1], [0, 0]],
    [[7, 7], [7, 6]],
    [[7, 6], [7, 7]]
  ]
}
```

- `size`: Dimension of the board grid (e.g., 16 for a 16x16 board).
- `robot_positions`: Starting coordinates `[row, col]` for the four robots (red, blue, green, orange).
- `targets`: List of target objects containing `color` (`"red"`, `"blue"`, `"green"`, `"orange"`, or `"any"`) and `pos` `[row, col]`.
- `walls`: List of bidirectional wall segments defined between two adjacent cell coordinates.

## Authors & Academic Context

This project was developed in an academic environment at the Faculty of Engineering of the University of Porto (FEUP) for the Artificial Intelligence (*Inteligência Artificial* - IA) course.

**Authors:**
- Vasco Gonçalves
- Catarina Bastos
- Martim Neves

