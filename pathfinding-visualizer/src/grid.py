"""Grid model for pathfinding.

A Grid stores which cells are walls, an optional per-cell movement cost
(terrain weight), and provides neighbour queries used by the search
algorithms. Everything is deterministic given a seed so that runs are
reproducible.
"""

from __future__ import annotations

import random
from typing import Iterator, List, Optional, Tuple

Cell = Tuple[int, int]


class Grid:
    """A rectangular grid of cells.

    Coordinates are (row, col). Movement is 4-directional. A wall cell is
    impassable. Every non-wall cell has a positive movement cost stored in
    ``weights`` (default 1), which lets Dijkstra and A* account for terrain.
    """

    def __init__(self, rows: int, cols: int):
        if rows <= 0 or cols <= 0:
            raise ValueError("rows and cols must be positive")
        self.rows = rows
        self.cols = cols
        # walls[r][c] is True when the cell is blocked.
        self.walls = [[False] * cols for _ in range(rows)]
        # weights[r][c] is the cost to enter that cell.
        self.weights = [[1] * cols for _ in range(rows)]

    def in_bounds(self, cell: Cell) -> bool:
        r, c = cell
        return 0 <= r < self.rows and 0 <= c < self.cols

    def is_wall(self, cell: Cell) -> bool:
        r, c = cell
        return self.walls[r][c]

    def is_free(self, cell: Cell) -> bool:
        return self.in_bounds(cell) and not self.is_wall(cell)

    def cost(self, cell: Cell) -> int:
        """Cost of stepping into ``cell``."""
        r, c = cell
        return self.weights[r][c]

    def set_wall(self, cell: Cell, value: bool = True) -> None:
        r, c = cell
        self.walls[r][c] = value

    def set_weight(self, cell: Cell, weight: int) -> None:
        if weight <= 0:
            raise ValueError("weight must be positive")
        r, c = cell
        self.weights[r][c] = weight

    def neighbors(self, cell: Cell) -> Iterator[Cell]:
        """Yield the free 4-connected neighbours of ``cell``."""
        r, c = cell
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nxt = (r + dr, c + dc)
            if self.is_free(nxt):
                yield nxt

    def random_obstacles(
        self, density: float, seed: int, protect: Optional[List[Cell]] = None
    ) -> None:
        """Scatter walls across the grid with the given density.

        ``protect`` cells (e.g. start and goal) are always left free.
        """
        if not 0.0 <= density < 1.0:
            raise ValueError("density must be in [0, 1)")
        rng = random.Random(seed)
        protected = set(protect or [])
        for r in range(self.rows):
            for c in range(self.cols):
                if (r, c) in protected:
                    continue
                self.walls[r][c] = rng.random() < density

    def add_weighted_region(
        self, top_left: Cell, bottom_right: Cell, weight: int
    ) -> None:
        """Mark a rectangular block of terrain with a higher entry cost."""
        (r0, c0), (r1, c1) = top_left, bottom_right
        for r in range(r0, r1 + 1):
            for c in range(c0, c1 + 1):
                if self.in_bounds((r, c)):
                    self.set_weight((r, c), weight)


def make_maze(rows: int, cols: int, seed: int) -> Grid:
    """Build a perfect maze using randomized depth-first search.

    Walls sit between cells on a grid where odd coordinates are passages.
    The result is fully connected, so a path between any two open cells
    always exists.
    """
    grid = Grid(rows, cols)
    # Start with everything walled off.
    for r in range(rows):
        for c in range(cols):
            grid.walls[r][c] = True

    rng = random.Random(seed)
    start = (1, 1)
    grid.walls[start[0]][start[1]] = False
    stack = [start]
    while stack:
        r, c = stack[-1]
        candidates = []
        for dr, dc in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            nr, nc = r + dr, c + dc
            if 0 < nr < rows - 1 and 0 < nc < cols - 1 and grid.walls[nr][nc]:
                candidates.append((nr, nc, dr, dc))
        if candidates:
            nr, nc, dr, dc = rng.choice(candidates)
            # Knock down the wall between the current and next cell.
            grid.walls[r + dr // 2][c + dc // 2] = False
            grid.walls[nr][nc] = False
            stack.append((nr, nc))
        else:
            stack.pop()
    return grid
