# Pathfinding Visualizer

Grid-based pathfinding with BFS, Dijkstra, and A*, plus matplotlib
visualizations that make it easy to see how much of the map each algorithm
has to explore before it reaches the goal.

## Overview

I built this to have a clean, self-contained reference for the three
classic grid search algorithms. Everything runs from scratch on a simple
grid model: free cells, walls, an optional per-cell terrain cost, a start,
and a goal. Each algorithm returns not just the path it found but the exact
order in which it expanded nodes, so the visualizations can shade the
explored region and you can compare the algorithms head to head on the same
map.

The headline result is the one everyone learns about but rarely sees on a
real map: BFS, Dijkstra, and A* all find an optimal path, but A* reaches the
goal after exploring far fewer cells because its heuristic points it in the
right direction.

## Features

- Grid model with walls, 4-directional movement, and weighted terrain.
- Reproducible maps: seeded random obstacles or a fully connected maze
  generated with randomized depth-first search.
- BFS, Dijkstra, and A* implemented from scratch, each returning the path,
  the ordered list of expanded nodes, and the total path cost.
- Per-algorithm grid figures showing walls, explored cells, and the final
  path.
- A comparison bar chart of nodes expanded and path length across all three
  algorithms on the same map.
- A test suite covering optimality, heuristic admissibility, and the
  no-path case.

## Tech stack

- Python 3.9
- numpy for the grid raster
- matplotlib (Agg backend) for the figures
- pytest for the tests

## How to run

```bash
pip install -r requirements.txt

# Generate all figures and results/results.md
python3 main.py

# Run the tests
python3 -m pytest -q
```

The run finishes in a couple of seconds and writes everything into
`results/`.

## Algorithms explained briefly

**BFS (breadth-first search).** Explores the grid in expanding rings from
the start, one step at a time. Because every move counts equally, the first
time it reaches the goal it has found a path with the fewest steps. It does
not look at terrain cost, so on a weighted map it minimizes hop count rather
than total cost.

**Dijkstra.** A best-first search that always expands the cheapest reachable
node so far, using a binary heap (`heapq`). It accounts for terrain weights,
so it finds the least-cost path. With no directional guidance it tends to
expand a wide area around the start.

**A\*.** Dijkstra with a heuristic. It orders the frontier by
`cost_so_far + heuristic(node, goal)`, where the heuristic estimates the
remaining distance (Manhattan distance on a 4-connected grid). As long as
the heuristic never overestimates the true remaining cost, A* returns the
same optimal path as Dijkstra while expanding far fewer nodes, because it
prefers cells that head toward the goal.

## Results

Map: a 25x25 grid (seed 11) with 20% random obstacles and a weighted terrain
band (cost 5) running across the middle rows. Start is the top-left corner,
goal is the bottom-right.

| Algorithm | Nodes expanded | Path length (steps) | Path cost |
| --------- | -------------- | ------------------- | --------- |
| BFS       | 499            | 48                  | 64        |
| Dijkstra  | 499            | 48                  | 60        |
| A*        | 303            | 48                  | 60        |

A* expands 303 nodes against Dijkstra's 499, a 39% reduction from the
Manhattan heuristic, while landing on the same optimal cost of 60. BFS
matches the step count but reports a higher traversal cost because it
ignores the weighted band.

### Grid visualizations

Dark cells are walls, light blue cells are explored, yellow is the final
path, green is the start, red is the goal.

BFS:

![BFS](results/bfs.png)

Dijkstra:

![Dijkstra](results/dijkstra.png)

A*:

![A*](results/astar.png)

### Comparison

![Comparison of nodes expanded and path length](results/comparison.png)

The bar chart makes the point directly: the path length bars are identical
across all three algorithms, while A*'s nodes-expanded bar is visibly
shorter than Dijkstra's and BFS's.

## Project structure

```
pathfinding-visualizer/
├── main.py                 # runs all algorithms, writes results/
├── src/
│   ├── grid.py             # Grid model, random obstacles, maze generator
│   ├── algorithms.py       # BFS, Dijkstra, A*, SearchResult
│   └── visualize.py        # matplotlib rendering helpers
├── tests/
│   └── test_pathfinding.py # correctness and edge-case tests
├── results/                # generated figures and results.md
├── requirements.txt
├── LICENSE
└── README.md
```

## Extensions

- Add diagonal movement with an octile-distance heuristic.
- Support weighted A* or a tunable heuristic to trade optimality for speed.
- Animate the expansion order frame by frame into a GIF.
- Add a bidirectional search and compare its expansion count.
- Wire the grid model to an interactive front end for drawing walls.
