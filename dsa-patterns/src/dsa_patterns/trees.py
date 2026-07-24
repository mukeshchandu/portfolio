"""Binary tree patterns.

Trees are traversed either breadth-first (level by level, with a queue) or
depth-first (recursion or an explicit stack).
"""
from __future__ import annotations

from collections import deque
from typing import List, Optional

from .common import TreeNode


def level_order(root: Optional[TreeNode]) -> List[List[int]]:
    """Breadth-first level-order traversal grouped by depth.

    Approach: a queue processes one full level at a time using its current size.

    Time: O(n)  Space: O(n)
    """
    if root is None:
        return []
    result: List[List[int]] = []
    queue = deque([root])
    while queue:
        level = []
        for _ in range(len(queue)):
            node = queue.popleft()
            level.append(node.val)
            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)
        result.append(level)
    return result


def inorder(root: Optional[TreeNode]) -> List[int]:
    """Depth-first in-order traversal (left, node, right).

    Time: O(n)  Space: O(h)
    """
    out: List[int] = []

    def walk(node: Optional[TreeNode]) -> None:
        if node is None:
            return
        walk(node.left)
        out.append(node.val)
        walk(node.right)

    walk(root)
    return out


def preorder(root: Optional[TreeNode]) -> List[int]:
    """Depth-first pre-order traversal (node, left, right).

    Time: O(n)  Space: O(h)
    """
    out: List[int] = []

    def walk(node: Optional[TreeNode]) -> None:
        if node is None:
            return
        out.append(node.val)
        walk(node.left)
        walk(node.right)

    walk(root)
    return out


def postorder(root: Optional[TreeNode]) -> List[int]:
    """Depth-first post-order traversal (left, right, node).

    Time: O(n)  Space: O(h)
    """
    out: List[int] = []

    def walk(node: Optional[TreeNode]) -> None:
        if node is None:
            return
        walk(node.left)
        walk(node.right)
        out.append(node.val)

    walk(root)
    return out


def max_depth(root: Optional[TreeNode]) -> int:
    """Maximum root-to-leaf depth of a binary tree.

    Approach: depth of a node is one plus the deeper of its two subtrees.

    Time: O(n)  Space: O(h)
    """
    if root is None:
        return 0
    return 1 + max(max_depth(root.left), max_depth(root.right))


def is_valid_bst(root: Optional[TreeNode]) -> bool:
    """Validate that a tree is a binary search tree.

    Approach: recurse while narrowing an open (low, high) range each node must
    fall strictly inside.

    Time: O(n)  Space: O(h)
    """
    def valid(node: Optional[TreeNode], low: float, high: float) -> bool:
        if node is None:
            return True
        if not (low < node.val < high):
            return False
        return valid(node.left, low, node.val) and valid(node.right, node.val, high)

    return valid(root, float("-inf"), float("inf"))


def lowest_common_ancestor(
    root: Optional[TreeNode], p: int, q: int
) -> Optional[TreeNode]:
    """Lowest common ancestor of two values in a binary tree.

    Approach: the LCA is the deepest node where p and q split into different
    subtrees (or a node that is itself one of the targets).

    Time: O(n)  Space: O(h)
    """
    if root is None or root.val == p or root.val == q:
        return root
    left = lowest_common_ancestor(root.left, p, q)
    right = lowest_common_ancestor(root.right, p, q)
    if left is not None and right is not None:
        return root
    return left if left is not None else right
