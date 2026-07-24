"""Rendering helpers for grids and algorithm comparisons.

Uses the non-interactive Agg backend so figures are written straight to
disk without needing a display.
"""

from __future__ import annotations

from typing import Dict, List

import matplotlib

matplotlib.use("Agg")  # must precede pyplot import; no interactive display

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

from .algorithms import SearchResult
from .grid import Cell, Grid

# Integer codes painted into the background raster.
_FREE, _WALL, _EXPANDED, _PATH, _START, _GOAL = range(6)
_COLORS = ["#f5f5f5", "#2b2b2b", "#9ecae1", "#f6c343", "#2ca25f", "#de2d26"]
_CMAP = ListedColormap(_COLORS)


def render_result(
    grid: Grid,
    start: Cell,
    goal: Cell,
    result: SearchResult,
    title: str,
    out_path: str,
) -> None:
    """Draw walls, explored cells and the final path, then save to disk."""
    raster = np.zeros((grid.rows, grid.cols), dtype=int)
    for r in range(grid.rows):
        for c in range(grid.cols):
            if grid.walls[r][c]:
                raster[r][c] = _WALL

    for cell in result.expanded:
        if cell not in (start, goal):
            raster[cell[0]][cell[1]] = _EXPANDED
    for cell in result.path:
        if cell not in (start, goal):
            raster[cell[0]][cell[1]] = _PATH
    raster[start[0]][start[1]] = _START
    raster[goal[0]][goal[1]] = _GOAL

    fig, ax = plt.subplots(figsize=(6, 6))
    ax.imshow(raster, cmap=_CMAP, vmin=0, vmax=5)
    ax.set_xticks([])
    ax.set_yticks([])
    subtitle = (
        f"expanded={result.nodes_expanded}  "
        f"path length={result.path_length}  cost={result.cost:g}"
        if result.found
        else "no path found"
    )
    ax.set_title(f"{title}\n{subtitle}", fontsize=12)

    legend = [
        Patch(facecolor=_COLORS[_START], label="start"),
        Patch(facecolor=_COLORS[_GOAL], label="goal"),
        Patch(facecolor=_COLORS[_WALL], label="wall"),
        Patch(facecolor=_COLORS[_EXPANDED], label="explored"),
        Patch(facecolor=_COLORS[_PATH], label="path"),
    ]
    ax.legend(
        handles=legend,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.03),
        ncol=5,
        frameon=False,
        fontsize=9,
    )
    fig.tight_layout()
    fig.savefig(out_path, dpi=120, bbox_inches="tight")
    plt.close(fig)


def render_comparison(
    results: Dict[str, SearchResult], out_path: str
) -> None:
    """Grouped bar chart of nodes expanded and path length per algorithm."""
    names: List[str] = list(results.keys())
    expanded = [results[n].nodes_expanded for n in names]
    lengths = [results[n].path_length for n in names]

    x = np.arange(len(names))
    width = 0.38

    fig, ax = plt.subplots(figsize=(7, 5))
    bars1 = ax.bar(x - width / 2, expanded, width, label="nodes expanded",
                   color="#9ecae1")
    bars2 = ax.bar(x + width / 2, lengths, width, label="path length",
                   color="#f6c343")

    ax.set_xticks(x)
    ax.set_xticklabels(names)
    ax.set_ylabel("count")
    ax.set_title("Algorithm comparison on the same map")
    ax.legend()

    for bars in (bars1, bars2):
        for bar in bars:
            height = bar.get_height()
            ax.annotate(
                f"{int(height)}",
                xy=(bar.get_x() + bar.get_width() / 2, height),
                xytext=(0, 3),
                textcoords="offset points",
                ha="center",
                fontsize=9,
            )

    fig.tight_layout()
    fig.savefig(out_path, dpi=120)
    plt.close(fig)
