# Results

Map: 25x25 grid, seed 11, 20% random obstacles, with a weighted terrain band (cost 5) across the middle rows.

| Algorithm | Nodes expanded | Path length (steps) | Path cost |
| --------- | -------------- | ------------------- | --------- |
| BFS | 499 | 48 | 64 |
| Dijkstra | 499 | 48 | 60 |
| A* | 303 | 48 | 60 |

## Observations

- A* expanded 303 nodes versus Dijkstra's 499, a 39% reduction from the Manhattan heuristic.
- Dijkstra and A* agree on the least-cost path (cost 60), since the Manhattan heuristic is admissible.
- BFS minimises the number of steps, not the weighted cost, so it can report a cheaper hop count but a higher traversal cost when terrain weights are present.

## Figures

![BFS](bfs.png)
![Dijkstra](dijkstra.png)
![A*](astar.png)
![Comparison](comparison.png)
