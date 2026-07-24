import unittest

from dsa_patterns.dynamic_programming import (
    climbing_stairs,
    coin_change,
    fibonacci,
    knapsack_01,
    longest_common_subsequence,
    longest_increasing_subsequence,
)


class TestFibonacci(unittest.TestCase):
    def test_base(self):
        self.assertEqual(fibonacci(0), 0)
        self.assertEqual(fibonacci(1), 1)

    def test_tenth(self):
        self.assertEqual(fibonacci(10), 55)

    def test_larger(self):
        self.assertEqual(fibonacci(20), 6765)


class TestClimbingStairs(unittest.TestCase):
    def test_small(self):
        self.assertEqual(climbing_stairs(2), 2)
        self.assertEqual(climbing_stairs(3), 3)

    def test_five(self):
        self.assertEqual(climbing_stairs(5), 8)


class TestCoinChange(unittest.TestCase):
    def test_example(self):
        self.assertEqual(coin_change([1, 2, 5], 11), 3)

    def test_impossible(self):
        self.assertEqual(coin_change([2], 3), -1)

    def test_zero(self):
        self.assertEqual(coin_change([1], 0), 0)


class TestLongestCommonSubsequence(unittest.TestCase):
    def test_example(self):
        self.assertEqual(longest_common_subsequence("abcde", "ace"), 3)

    def test_none(self):
        self.assertEqual(longest_common_subsequence("abc", "def"), 0)

    def test_identical(self):
        self.assertEqual(longest_common_subsequence("abc", "abc"), 3)


class TestKnapsack01(unittest.TestCase):
    def test_example(self):
        self.assertEqual(knapsack_01([1, 3, 4, 5], [1, 4, 5, 7], 7), 9)

    def test_zero_capacity(self):
        self.assertEqual(knapsack_01([1, 2], [10, 20], 0), 0)

    def test_take_all(self):
        self.assertEqual(knapsack_01([1, 2], [10, 20], 5), 30)


class TestLongestIncreasingSubsequence(unittest.TestCase):
    def test_example(self):
        self.assertEqual(longest_increasing_subsequence([10, 9, 2, 5, 3, 7, 101, 18]), 4)

    def test_all_equal(self):
        self.assertEqual(longest_increasing_subsequence([7, 7, 7]), 1)

    def test_empty(self):
        self.assertEqual(longest_increasing_subsequence([]), 0)

    def test_sorted(self):
        self.assertEqual(longest_increasing_subsequence([1, 2, 3, 4]), 4)


if __name__ == "__main__":
    unittest.main()
