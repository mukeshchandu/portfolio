import unittest

from dsa_patterns.arrays_two_pointers import (
    container_with_most_water,
    remove_duplicates,
    trapping_rain_water,
    two_sum_sorted,
)


class TestTwoSumSorted(unittest.TestCase):
    def test_pair_found(self):
        self.assertEqual(two_sum_sorted([2, 7, 11, 15], 9), [1, 2])

    def test_pair_at_ends(self):
        self.assertEqual(two_sum_sorted([1, 2, 3, 4, 6], 7), [1, 5])

    def test_no_pair(self):
        self.assertEqual(two_sum_sorted([1, 2, 3], 100), [])

    def test_negatives(self):
        self.assertEqual(two_sum_sorted([-5, -2, 0, 3, 8], 1), [2, 4])


class TestContainerWithMostWater(unittest.TestCase):
    def test_example(self):
        self.assertEqual(container_with_most_water([1, 8, 6, 2, 5, 4, 8, 3, 7]), 49)

    def test_two_bars(self):
        self.assertEqual(container_with_most_water([1, 1]), 1)

    def test_decreasing(self):
        self.assertEqual(container_with_most_water([4, 3, 2, 1, 4]), 16)


class TestTrappingRainWater(unittest.TestCase):
    def test_example(self):
        self.assertEqual(trapping_rain_water([0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]), 6)

    def test_empty(self):
        self.assertEqual(trapping_rain_water([]), 0)

    def test_no_trap(self):
        self.assertEqual(trapping_rain_water([1, 2, 3, 4]), 0)

    def test_valley(self):
        self.assertEqual(trapping_rain_water([4, 2, 0, 3, 2, 5]), 9)


class TestRemoveDuplicates(unittest.TestCase):
    def test_basic(self):
        nums = [1, 1, 2]
        length = remove_duplicates(nums)
        self.assertEqual(length, 2)
        self.assertEqual(nums[:length], [1, 2])

    def test_longer(self):
        nums = [0, 0, 1, 1, 1, 2, 2, 3, 3, 4]
        length = remove_duplicates(nums)
        self.assertEqual(nums[:length], [0, 1, 2, 3, 4])

    def test_empty(self):
        self.assertEqual(remove_duplicates([]), 0)

    def test_all_unique(self):
        nums = [1, 2, 3]
        self.assertEqual(remove_duplicates(nums), 3)


if __name__ == "__main__":
    unittest.main()
