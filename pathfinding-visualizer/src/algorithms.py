"""Pathfinding algorithms implemented from scratch.

Each function returns a :class:`SearchResult` carrying the discovered path,
the ordered list of expanded (visited) nodes, and the total path cost. The
expansion order is what the visualizations shade so you can see how much of
the grid each algorithm explored.
"""

from __future__ import annotations

import heapq
from collections import deque
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional

from .grid import Cell, Grid


@dataclass
class SearchResult:
    """Outcome of a single search run."""

    path: List[Cell]
    expanded: List[Cell]
    cost: float
    found: bool = field(default=True)

    @property
    def nodes_expanded(self) -> int:
        return len(self.expanded)

    @property
    def path_length(self) -> int:
        """Number of steps in the path (edges), or 0 when no path."""
        return max(len(self.path) - 1, 0) if self.path else 0


def _reconstruct(came_from: Dict[Cell, Cell], start: Cell, goal: Cell) -> List[Cell]:
    """Walk the predecessor map back from goal to start."""
    path = [goal]
    node = goal
    while node != start:
        node = came_from[node]
        path.append(node)
    path.reverse()
    return path


def bfs(grid: Grid, start: Cell, goal: Cell) -> SearchResult:
    """Breadth-first search: shortest path by number of steps.

    BFS ignores terrain weights, so it minimises the hop count rather than
    the weighted cost. On an unweighted grid it is optimal.
    """
    if start == goal:
        return SearchResult(path=[start], expanded=[start], cost=0.0)

    frontier = deque([start])
    came_from: Dict[Cell, Optional[Cell]] = {start: None}
    expanded: List[Cell] = []

    while frontier:
        current = frontier.popleft()
        expanded.append(current)
        if current == goal:
            path = _reconstruct(came_from, start, goal)
            cost = sum(grid.cost(c) for c in path[1:])
            return SearchResult(path=path, expanded=expanded, cost=float(cost))
        for nxt in grid.neighbors(current):
            if nxt not in came_from:
                came_from[nxt] = current
                frontier.append(nxt)

    return SearchResult(path=[], expanded=expanded, cost=float("inf"), found=False)


def dijkstra(grid: Grid, start: Cell, goal: Cell) -> SearchResult:
    """Dijkstra's algorithm: least-cost path honouring terrain weights."""
    frontier: List = []
    counter = 0  # tie-breaker keeps the heap comparisons total-ordered
    heapq.heappush(frontier, (0.0, counter, start))
    came_from: Dict[Cell, Optional[Cell]] = {start: None}
    cost_so_far: Dict[Cell, float] = {start: 0.0}
    expanded: List[Cell] = []
    seen = set()

    while frontier:
        current_cost, _, current = heapq.heappop(frontier)
        if current in seen:
            continue
        seen.add(current)
        expanded.append(current)
        if current == goal:
            path = _reconstruct(came_from, start, goal)
            return SearchResult(path=path, expanded=expanded, cost=current_cost)
        for nxt in grid.neighbors(current):
            new_cost = cost_so_far[current] + grid.cost(nxt)
            if nxt not in cost_so_far or new_cost < cost_so_far[nxt]:
                cost_so_far[nxt] = new_cost
                came_from[nxt] = current
                counter += 1
                heapq.heappush(frontier, (new_cost, counter, nxt))

    return SearchResult(path=[], expanded=expanded, cost=float("inf"), found=False)


def manhattan(a: Cell, b: Cell) -> float:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def euclidean(a: Cell, b: Cell) -> float:
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5


def astar(
    grid: Grid,
    start: Cell,
    goal: Cell,
    heuristic: Callable[[Cell, Cell], float] = manhattan,
) -> SearchResult:
    """A* search: Dijkstra guided toward the goal by a heuristic.

    With an admissible heuristic (Manhattan on a 4-connected unit grid),
    A* finds the same optimal cost as Dijkstra while expanding fewer nodes.
    """
    frontier: List = []
    counter = 0
    heapq.heappush(frontier, (heuristic(start, goal), counter, start))
    came_from: Dict[Cell, Optional[Cell]] = {start: None}
    cost_so_far: Dict[Cell, float] = {start: 0.0}
    expanded: List[Cell] = []
    seen = set()

    while frontier:
        _, _, current = heapq.heappop(frontier)
        if current in seen:
            continue
        seen.add(current)
        expanded.append(current)
        if current == goal:
            path = _reconstruct(came_from, start, goal)
            return SearchResult(
                path=path, expanded=expanded, cost=cost_so_far[goal]
            )
        for nxt in grid.neighbors(current):
            new_cost = cost_so_far[current] + grid.cost(nxt)
            if nxt not in cost_so_far or new_cost < cost_so_far[nxt]:
                cost_so_far[nxt] = new_cost
                came_from[nxt] = current
                priority = new_cost + heuristic(nxt, goal)
                counter += 1
                heapq.heappush(frontier, (priority, counter, nxt))

    return SearchResult(path=[], expanded=expanded, cost=float("inf"), found=False)


ALGORITHMS = {
    "BFS": bfs,
    "Dijkstra": dijkstra,
    "A*": astar,
}
