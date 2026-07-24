import unittest

from dsa_patterns.backtracking import (
    combination_sum,
    permutations,
    solve_n_queens,
    subsets,
)


class TestSubsets(unittest.TestCase):
    def _normalize(self, subs):
        return sorted(sorted(s) for s in subs)

    def test_example(self):
        result = subsets([1, 2, 3])
        self.assertEqual(len(result), 8)
        self.assertIn([], result)
        self.assertIn([1, 2, 3], result)

    def test_empty(self):
        self.assertEqual(subsets([]), [[]])

    def test_single(self):
        self.assertEqual(self._normalize(subsets([1])), [[], [1]])


class TestPermutations(unittest.TestCase):
    def _normalize(self, perms):
        return sorted(perms)

    def test_example(self):
        result = permutations([1, 2, 3])
        self.assertEqual(len(result), 6)
        self.assertIn([1, 2, 3], result)
        self.assertIn([3, 2, 1], result)

    def test_two(self):
        self.assertEqual(self._normalize(permutations([0, 1])), [[0, 1], [1, 0]])

    def test_single(self):
        self.assertEqual(permutations([5]), [[5]])


class TestCombinationSum(unittest.TestCase):
    def _normalize(self, combos):
        return sorted(sorted(c) for c in combos)

    def test_example(self):
        result = combination_sum([2, 3, 6, 7], 7)
        self.assertEqual(self._normalize(result), self._normalize([[2, 2, 3], [7]]))

    def test_no_solution(self):
        self.assertEqual(combination_sum([2], 3), [])

    def test_reuse(self):
        result = combination_sum([2, 3, 5], 8)
        self.assertEqual(
            self._normalize(result),
            self._normalize([[2, 2, 2, 2], [2, 3, 3], [3, 5]]),
        )


class TestNQueens(unittest.TestCase):
    def test_one(self):
        self.assertEqual(solve_n_queens(1), 1)

    def test_four(self):
        self.assertEqual(solve_n_queens(4), 2)

    def test_impossible(self):
        self.assertEqual(solve_n_queens(2), 0)
        self.assertEqual(solve_n_queens(3), 0)

    def test_eight(self):
        self.assertEqual(solve_n_queens(8), 92)


if __name__ == "__main__":
    unittest.main()
