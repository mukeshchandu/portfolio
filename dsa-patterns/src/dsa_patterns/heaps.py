"""Heap (priority queue) patterns.

A binary heap gives O(log n) push and pop of the smallest element, which is the
right tool whenever you repeatedly need the current extreme of a changing set.
"""
from __future__ import annotations

import heapq
from typing import List, Optional

from .common import ListNode


def kth_largest(nums: List[int], k: int) -> int:
    """Return the kth largest element in an array.

    Approach: keep a min-heap of size k; its root is always the kth largest seen
    so far, so smaller elements are discarded cheaply.

    Time: O(n log k)  Space: O(k)
    """
    heap: List[int] = []
    for value in nums:
        heapq.heappush(heap, value)
        if len(heap) > k:
            heapq.heappop(heap)
    return heap[0]


def top_k_frequent(nums: List[int], k: int) -> List[int]:
    """Return the k most frequent elements using a heap.

    Approach: count frequencies, then use a heap over (frequency, value) to pull
    the k largest.

    Time: O(n log k)  Space: O(n)
    """
    from collections import Counter

    counts = Counter(nums)
    return [value for value, _ in heapq.nlargest(k, counts.items(), key=lambda kv: kv[1])]


def merge_k_sorted_lists(lists: List[Optional[ListNode]]) -> Optional[ListNode]:
    """Merge k sorted linked lists into one sorted list.

    Approach: a heap holds the current front node of each list; pop the smallest,
    append it, and push its successor. Index in the tuple breaks val ties.

    Time: O(N log k)  Space: O(k)
    """
    heap = []
    for i, node in enumerate(lists):
        if node is not None:
            heapq.heappush(heap, (node.val, i, node))
    dummy = ListNode()
    tail = dummy
    while heap:
        _, i, node = heapq.heappop(heap)
        tail.next = node
        tail = tail.next
        if node.next is not None:
            heapq.heappush(heap, (node.next.val, i, node.next))
    return dummy.next
