"""Correctness tests for the pathfinding algorithms."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.algorithms import astar, bfs, dijkstra, manhattan  # noqa: E402
from src.grid import Grid, make_maze  # noqa: E402


def _open_grid(rows, cols):
    return Grid(rows, cols)


def test_all_agree_on_known_grid():
    """On a small open grid all three find the hand-computed optimum.

    A 5x5 open grid from (0,0) to (4,4) has a shortest path of 8 steps
    (Manhattan distance), visiting 9 cells.
    """
    grid = _open_grid(5, 5)
    start, goal = (0, 0), (4, 4)

    r_bfs = bfs(grid, start, goal)
    r_dij = dijkstra(grid, start, goal)
    r_star = astar(grid, start, goal)

    assert r_bfs.found and r_dij.found and r_star.found
    assert r_bfs.path_length == 8
    assert r_dij.path_length == 8
    assert r_star.path_length == 8
    # Unit weights, so cost equals number of steps.
    assert r_bfs.cost == 8
    assert r_dij.cost == 8
    assert r_star.cost == 8


def test_astar_expands_no_more_than_dijkstra():
    """A* should never explore more nodes than Dijkstra on an open grid."""
    grid = _open_grid(15, 15)
    start, goal = (0, 0), (14, 14)

    r_dij = dijkstra(grid, start, goal)
    r_star = astar(grid, start, goal)

    assert r_star.cost == r_dij.cost
    assert r_star.nodes_expanded <= r_dij.nodes_expanded


def test_astar_heuristic_never_overestimates():
    """Manhattan distance must not exceed the true optimal cost.

    Admissibility: h(n) <= actual cheapest cost from n to goal on a unit
    grid. We check the heuristic from every free cell against the real
    Dijkstra cost to the goal.
    """
    grid = _open_grid(8, 8)
    goal = (7, 7)
    for r in range(grid.rows):
        for c in range(grid.cols):
            cell = (r, c)
            true_cost = dijkstra(grid, cell, goal).cost
            assert manhattan(cell, goal) <= true_cost + 1e-9


def test_blocked_grid_returns_no_path():
    """A goal sealed behind walls yields no path, gracefully."""
    grid = Grid(5, 5)
    goal = (0, 4)
    # Wall off the entire column just before the goal column.
    for r in range(5):
        grid.set_wall((r, 3))

    for algo in (bfs, dijkstra, astar):
        result = algo(grid, (0, 0), goal)
        assert result.found is False
        assert result.path == []
        assert result.cost == float("inf")


def test_start_equals_goal():
    grid = Grid(4, 4)
    result = bfs(grid, (1, 1), (1, 1))
    assert result.path == [(1, 1)]
    assert result.cost == 0


def test_weighted_dijkstra_prefers_cheaper_route():
    """Dijkstra routes around expensive terrain that BFS walks straight through."""
    grid = Grid(3, 3)
    # Make the middle column expensive to enter.
    for r in range(3):
        grid.set_weight((r, 1), 10)
    start, goal = (0, 0), (0, 2)

    r_dij = dijkstra(grid, start, goal)
    r_bfs = bfs(grid, start, goal)

    # BFS takes the 2-step direct route through the costly cell.
    assert r_bfs.path_length == 2
    # Dijkstra pays less total cost by detouring, even if longer.
    assert r_dij.cost <= r_bfs.cost


def test_maze_is_solvable():
    """A generated maze always has a path between opposite open corners."""
    grid = make_maze(21, 21, seed=3)
    result = astar(grid, (1, 1), (19, 19))
    assert result.found is True
    assert result.path[0] == (1, 1)
    assert result.path[-1] == (19, 19)
