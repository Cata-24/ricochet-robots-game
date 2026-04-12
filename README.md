# Ricochet Robots AI Solver

This project is a Python implementation of the Ricochet Robots puzzle. It includes a graphical user interface (GUI) for manual play and an automated benchmarking tool to test different AI search algorithms.

## 1. Dependencies

The project uses Python 3 and the following libraries:

* `pygame`: For the graphical interface and animations.
* `tkinter`: For file dialogs (built-in with most Python installations).
* Standard Libraries: `json`, `threading`, `math`, `csv`, `tracemalloc`, `time`, `collections`, `queue`, `itertools`, `random`, `sys`.

### Installation

To install the required `pygame` library, run:

```bash
pip install pygame
```

## 2. How to Run

### Graphical Game

To play the game manually or watch the AI solve levels in real-time, run the visualizer:

```bash
python game_visualizer.py
```

### Benchmarking Tool

To run all search algorithms across multiple levels and generate a performance report (`search_benchmarks.csv`), run:

```bash
python benchmark.py
```

## 3. How to Use

### Playing the Game

1. **Select Robot:** Click on a robot on the grid with the mouse.
2. **Move:** Use the **Arrow Keys** (Up, Down, Left, Right) to slide the selected robot. It will slide until it hits a wall or another robot.
3. **Goal:** Position all required robots on their matching targets simultaneously.
4. **AI Solve:** Choose an algorithm from the UI menu and click **SOLVE** to watch the AI find the path.
5. **Hint:** Click **HINT** to see the next optimal move provided by the AI.

### Benchmarks

The `benchmark.py` script will output a CSV file. It measures:

* **Status:** Whether the algorithm succeeded or was aborted (hit the safety limit of `MAX_NODES_LIMIT` nodes).
* **Path Length:** The number of moves to the discovered solution.
* **Nodes Expanded:** How many nodes did the AI visit.
* **Time (ms):** How fast the algorithm finished.
* **Memory (MB):** Peak RAM usage during the search.
