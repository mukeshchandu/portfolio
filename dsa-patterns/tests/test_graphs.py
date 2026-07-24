import unittest

from dsa_patterns.graphs import (
    bfs,
    count_connected_components,
    dfs,
    dijkstra,
    number_of_islands,
    topological_sort,
)


class TestBfsDfs(unittest.TestCase):
    def setUp(self):
        self.graph = {0: [1, 2], 1: [2], 2: [0, 3], 3: [3]}

    def test_bfs(self):
        self.assertEqual(bfs(self.graph, 0), [0, 1, 2, 3])

    def test_dfs(self):
        self.assertEqual(dfs(self.graph, 0), [0, 1, 2, 3])


class TestNumberOfIslands(unittest.TestCase):
    def test_example(self):
        grid = [
            ["1", "1", "0", "0", "0"],
            ["1", "1", "0", "0", "0"],
            ["0", "0", "1", "0", "0"],
            ["0", "0", "0", "1", "1"],
        ]
        self.assertEqual(number_of_islands(grid), 3)

    def test_single_big(self):
        grid = [["1", "1"], ["1", "1"]]
        self.assertEqual(number_of_islands(grid), 1)

    def test_no_land(self):
        self.assertEqual(number_of_islands([["0", "0"], ["0", "0"]]), 0)

    def test_empty(self):
        self.assertEqual(number_of_islands([]), 0)


class TestTopologicalSort(unittest.TestCase):
    def test_valid_dag(self):
        order = topological_sort(4, [[0, 1], [0, 2], [1, 3], [2, 3]])
        self.assertEqual(len(order), 4)
        pos = {node: i for i, node in enumerate(order)}
        for src, dst in [[0, 1], [0, 2], [1, 3], [2, 3]]:
            self.assertLess(pos[src], pos[dst])

    def test_cycle(self):
        self.assertEqual(topological_sort(2, [[0, 1], [1, 0]]), [])


class TestDijkstra(unittest.TestCase):
    def test_example(self):
        graph = {
            0: [(1, 4), (2, 1)],
            1: [(3, 1)],
            2: [(1, 2), (3, 5)],
            3: [],
        }
        self.assertEqual(dijkstra(graph, 0), {0: 0, 2: 1, 1: 3, 3: 4})

    def test_single_node(self):
        self.assertEqual(dijkstra({0: []}, 0), {0: 0})


class TestConnectedComponents(unittest.TestCase):
    def test_two(self):
        self.assertEqual(count_connected_components(5, [[0, 1], [1, 2], [3, 4]]), 2)

    def test_all_isolated(self):
        self.assertEqual(count_connected_components(3, []), 3)

    def test_all_connected(self):
        self.assertEqual(count_connected_components(4, [[0, 1], [1, 2], [2, 3]]), 1)


if __name__ == "__main__":
    unittest.main()
