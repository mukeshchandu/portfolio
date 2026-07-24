"""Greedy patterns.

Greedy algorithms commit to the locally best choice at each step. They are only
correct when a local optimum provably leads to a global optimum.
"""
from __future__ import annotations

from typing import List


def can_jump(nums: List[int]) -> bool:
    """Determine whether you can reach the last index from the first.

    Approach: track the farthest reachable index; if the current index ever
    exceeds it the end is unreachable.

    Time: O(n)  Space: O(1)
    """
    farthest = 0
    for i, jump in enumerate(nums):
        if i > farthest:
            return False
        farthest = max(farthest, i + jump)
    return True


def merge_intervals(intervals: List[List[int]]) -> List[List[int]]:
    """Merge all overlapping intervals.

    Approach: sort by start, then extend the last kept interval whenever the next
    one overlaps it.

    Time: O(n log n)  Space: O(n)
    """
    if not intervals:
        return []
    ordered = sorted(intervals, key=lambda x: x[0])
    merged = [ordered[0][:]]
    for start, end in ordered[1:]:
        if start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return merged
