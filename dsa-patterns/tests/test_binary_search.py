import unittest

from dsa_patterns.binary_search import (
    binary_search,
    find_first_last,
    koko_eating_bananas,
    search_rotated,
)


class TestBinarySearch(unittest.TestCase):
    def test_found(self):
        self.assertEqual(binary_search([-1, 0, 3, 5, 9, 12], 9), 4)

    def test_not_found(self):
        self.assertEqual(binary_search([-1, 0, 3, 5, 9, 12], 2), -1)

    def test_empty(self):
        self.assertEqual(binary_search([], 1), -1)

    def test_single(self):
        self.assertEqual(binary_search([5], 5), 0)


class TestSearchRotated(unittest.TestCase):
    def test_found(self):
        self.assertEqual(search_rotated([4, 5, 6, 7, 0, 1, 2], 0), 4)

    def test_not_found(self):
        self.assertEqual(search_rotated([4, 5, 6, 7, 0, 1, 2], 3), -1)

    def test_no_rotation(self):
        self.assertEqual(search_rotated([1, 2, 3, 4], 3), 2)

    def test_single(self):
        self.assertEqual(search_rotated([1], 0), -1)


class TestFindFirstLast(unittest.TestCase):
    def test_range(self):
        self.assertEqual(find_first_last([5, 7, 7, 8, 8, 10], 8), [3, 4])

    def test_missing(self):
        self.assertEqual(find_first_last([5, 7, 7, 8, 8, 10], 6), [-1, -1])

    def test_empty(self):
        self.assertEqual(find_first_last([], 0), [-1, -1])

    def test_single_occurrence(self):
        self.assertEqual(find_first_last([1, 2, 3], 2), [1, 1])


class TestKokoEatingBananas(unittest.TestCase):
    def test_example(self):
        self.assertEqual(koko_eating_bananas([3, 6, 7, 11], 8), 4)

    def test_tight(self):
        self.assertEqual(koko_eating_bananas([30, 11, 23, 4, 20], 5), 30)

    def test_loose(self):
        self.assertEqual(koko_eating_bananas([30, 11, 23, 4, 20], 6), 23)


if __name__ == "__main__":
    unittest.main()
