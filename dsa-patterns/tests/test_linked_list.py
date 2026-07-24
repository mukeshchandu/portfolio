import unittest

from dsa_patterns.common import ListNode, build_linked_list, linked_list_to_list
from dsa_patterns.linked_list import (
    has_cycle,
    merge_two_sorted,
    remove_nth_from_end,
    reverse_list,
)


class TestReverseList(unittest.TestCase):
    def test_basic(self):
        head = build_linked_list([1, 2, 3, 4, 5])
        self.assertEqual(linked_list_to_list(reverse_list(head)), [5, 4, 3, 2, 1])

    def test_single(self):
        head = build_linked_list([1])
        self.assertEqual(linked_list_to_list(reverse_list(head)), [1])

    def test_empty(self):
        self.assertEqual(linked_list_to_list(reverse_list(None)), [])


class TestHasCycle(unittest.TestCase):
    def test_no_cycle(self):
        self.assertFalse(has_cycle(build_linked_list([1, 2, 3])))

    def test_empty(self):
        self.assertFalse(has_cycle(None))

    def test_with_cycle(self):
        a = ListNode(1)
        b = ListNode(2)
        c = ListNode(3)
        a.next = b
        b.next = c
        c.next = a
        self.assertTrue(has_cycle(a))


class TestMergeTwoSorted(unittest.TestCase):
    def test_basic(self):
        a = build_linked_list([1, 2, 4])
        b = build_linked_list([1, 3, 4])
        self.assertEqual(linked_list_to_list(merge_two_sorted(a, b)), [1, 1, 2, 3, 4, 4])

    def test_one_empty(self):
        a = build_linked_list([0])
        self.assertEqual(linked_list_to_list(merge_two_sorted(a, None)), [0])

    def test_both_empty(self):
        self.assertEqual(linked_list_to_list(merge_two_sorted(None, None)), [])


class TestRemoveNthFromEnd(unittest.TestCase):
    def test_middle(self):
        head = build_linked_list([1, 2, 3, 4, 5])
        self.assertEqual(linked_list_to_list(remove_nth_from_end(head, 2)), [1, 2, 3, 5])

    def test_head(self):
        head = build_linked_list([1, 2])
        self.assertEqual(linked_list_to_list(remove_nth_from_end(head, 2)), [2])

    def test_single(self):
        head = build_linked_list([1])
        self.assertEqual(linked_list_to_list(remove_nth_from_end(head, 1)), [])


if __name__ == "__main__":
    unittest.main()
