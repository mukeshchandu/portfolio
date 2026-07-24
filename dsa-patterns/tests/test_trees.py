import unittest

from dsa_patterns.common import build_tree
from dsa_patterns.trees import (
    inorder,
    is_valid_bst,
    level_order,
    lowest_common_ancestor,
    max_depth,
    postorder,
    preorder,
)


class TestLevelOrder(unittest.TestCase):
    def test_example(self):
        root = build_tree([3, 9, 20, None, None, 15, 7])
        self.assertEqual(level_order(root), [[3], [9, 20], [15, 7]])

    def test_empty(self):
        self.assertEqual(level_order(None), [])


class TestTraversals(unittest.TestCase):
    def setUp(self):
        # BST:      4
        #          / \
        #         2   6
        #        / \ / \
        #       1  3 5  7
        self.root = build_tree([4, 2, 6, 1, 3, 5, 7])

    def test_inorder(self):
        self.assertEqual(inorder(self.root), [1, 2, 3, 4, 5, 6, 7])

    def test_preorder(self):
        self.assertEqual(preorder(self.root), [4, 2, 1, 3, 6, 5, 7])

    def test_postorder(self):
        self.assertEqual(postorder(self.root), [1, 3, 2, 5, 7, 6, 4])


class TestMaxDepth(unittest.TestCase):
    def test_balanced(self):
        self.assertEqual(max_depth(build_tree([3, 9, 20, None, None, 15, 7])), 3)

    def test_empty(self):
        self.assertEqual(max_depth(None), 0)

    def test_left_skewed(self):
        self.assertEqual(max_depth(build_tree([1, 2, None, 3])), 3)


class TestIsValidBst(unittest.TestCase):
    def test_valid(self):
        self.assertTrue(is_valid_bst(build_tree([2, 1, 3])))

    def test_invalid(self):
        self.assertFalse(is_valid_bst(build_tree([5, 1, 4, None, None, 3, 6])))

    def test_empty(self):
        self.assertTrue(is_valid_bst(None))


class TestLowestCommonAncestor(unittest.TestCase):
    def setUp(self):
        self.root = build_tree([6, 2, 8, 0, 4, 7, 9])

    def test_split(self):
        self.assertEqual(lowest_common_ancestor(self.root, 2, 8).val, 6)

    def test_ancestor_is_node(self):
        self.assertEqual(lowest_common_ancestor(self.root, 2, 4).val, 2)


if __name__ == "__main__":
    unittest.main()
