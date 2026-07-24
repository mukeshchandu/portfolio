import unittest

from dsa_patterns.greedy import can_jump, merge_intervals


class TestCanJump(unittest.TestCase):
    def test_reachable(self):
        self.assertTrue(can_jump([2, 3, 1, 1, 4]))

    def test_unreachable(self):
        self.assertFalse(can_jump([3, 2, 1, 0, 4]))

    def test_single(self):
        self.assertTrue(can_jump([0]))


class TestMergeIntervals(unittest.TestCase):
    def test_example(self):
        self.assertEqual(
            merge_intervals([[1, 3], [2, 6], [8, 10], [15, 18]]),
            [[1, 6], [8, 10], [15, 18]],
        )

    def test_touching(self):
        self.assertEqual(merge_intervals([[1, 4], [4, 5]]), [[1, 5]])

    def test_empty(self):
        self.assertEqual(merge_intervals([]), [])

    def test_unsorted(self):
        self.assertEqual(merge_intervals([[5, 6], [1, 3], [2, 4]]), [[1, 4], [5, 6]])


if __name__ == "__main__":
    unittest.main()
