"""Graph patterns.

Graphs are represented here as adjacency lists (dict of node to neighbors) or
as grids. Traversal order (BFS vs DFS) and bookkeeping (visited, in-degree,
distances) drive most solutions.
"""
from __future__ import annotations

import heapq
from collections import defaultdict, deque
from typing import Dict, List

from .common import DSU


def bfs(graph: Dict[int, List[int]], start: int) -> List[int]:
    """Breadth-first traversal order from a start node.

    Time: O(V + E)  Space: O(V)
    """
    visited = {start}
    order: List[int] = []
    queue = deque([start])
    while queue:
        node = queue.popleft()
        order.append(node)
        for neighbor in graph.get(node, []):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)
    return order


def dfs(graph: Dict[int, List[int]], start: int) -> List[int]:
    """Depth-first traversal order from a start node.

    Time: O(V + E)  Space: O(V)
    """
    visited = set()
    order: List[int] = []

    def walk(node: int) -> None:
        visited.add(node)
        order.append(node)
        for neighbor in graph.get(node, []):
            if neighbor not in visited:
                walk(neighbor)

    walk(start)
    return order


def number_of_islands(grid: List[List[str]]) -> int:
    """Count islands of '1' cells connected horizontally or vertically.

    Approach: scan the grid; every unvisited land cell starts a flood fill that
    sinks its whole island so it is only counted once.

    Time: O(rows * cols)  Space: O(rows * cols)
    """
    if not grid or not grid[0]:
        return 0
    rows, cols = len(grid), len(grid[0])
    seen = set()
    count = 0

    def sink(r: int, c: int) -> None:
        stack = [(r, c)]
        while stack:
            x, y = stack.pop()
            if 0 <= x < rows and 0 <= y < cols and (x, y) not in seen and grid[x][y] == "1":
                seen.add((x, y))
                stack.extend([(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)])

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "1" and (r, c) not in seen:
                count += 1
                sink(r, c)
    return count


def topological_sort(num_nodes: int, edges: List[List[int]]) -> List[int]:
    """Kahn's algorithm topological ordering of a DAG.

    Approach: repeatedly emit nodes with in-degree zero and decrement the
    in-degree of their successors. An empty result signals a cycle.

    Time: O(V + E)  Space: O(V + E)
    """
    adj = defaultdict(list)
    indegree = [0] * num_nodes
    for src, dst in edges:
        adj[src].append(dst)
        indegree[dst] += 1
    queue = deque(node for node in range(num_nodes) if indegree[node] == 0)
    order: List[int] = []
    while queue:
        node = queue.popleft()
        order.append(node)
        for nxt in adj[node]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                queue.append(nxt)
    return order if len(order) == num_nodes else []


def dijkstra(graph: Dict[int, List[tuple]], start: int) -> Dict[int, int]:
    """Shortest path distances from start over non-negative weighted edges.

    Approach: a min-heap always expands the closest unsettled node, finalizing
    its distance. Graph maps node to a list of (neighbor, weight).

    Time: O((V + E) log V)  Space: O(V)
    """
    dist = {start: 0}
    heap = [(0, start)]
    while heap:
        d, node = heapq.heappop(heap)
        if d > dist.get(node, float("inf")):
            continue
        for neighbor, weight in graph.get(node, []):
            nd = d + weight
            if nd < dist.get(neighbor, float("inf")):
                dist[neighbor] = nd
                heapq.heappush(heap, (nd, neighbor))
    return dist


def count_connected_components(n: int, edges: List[List[int]]) -> int:
    """Number of connected components in an undirected graph via union-find.

    Approach: union the endpoints of every edge; the number of distinct roots
    left is the component count.

    Time: O(V + E * alpha(V))  Space: O(V)
    """
    dsu = DSU(n)
    for a, b in edges:
        dsu.union(a, b)
    return dsu.count
