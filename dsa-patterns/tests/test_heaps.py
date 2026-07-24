import unittest

from dsa_patterns.common import build_linked_list, linked_list_to_list
from dsa_patterns.heaps import kth_largest, merge_k_sorted_lists, top_k_frequent


class TestKthLargest(unittest.TestCase):
    def test_example(self):
        self.assertEqual(kth_largest([3, 2, 1, 5, 6, 4], 2), 5)

    def test_with_duplicates(self):
        self.assertEqual(kth_largest([3, 2, 3, 1, 2, 4, 5, 5, 6], 4), 4)

    def test_single(self):
        self.assertEqual(kth_largest([1], 1), 1)


class TestTopKFrequent(unittest.TestCase):
    def test_example(self):
        self.assertEqual(sorted(top_k_frequent([1, 1, 1, 2, 2, 3], 2)), [1, 2])

    def test_single(self):
        self.assertEqual(top_k_frequent([7, 7], 1), [7])


class TestMergeKSortedLists(unittest.TestCase):
    def test_example(self):
        lists = [
            build_linked_list([1, 4, 5]),
            build_linked_list([1, 3, 4]),
            build_linked_list([2, 6]),
        ]
        merged = merge_k_sorted_lists(lists)
        self.assertEqual(linked_list_to_list(merged), [1, 1, 2, 3, 4, 4, 5, 6])

    def test_empty_lists(self):
        self.assertEqual(linked_list_to_list(merge_k_sorted_lists([])), [])

    def test_some_empty(self):
        lists = [None, build_linked_list([0]), None]
        self.assertEqual(linked_list_to_list(merge_k_sorted_lists(lists)), [0])


if __name__ == "__main__":
    unittest.main()
