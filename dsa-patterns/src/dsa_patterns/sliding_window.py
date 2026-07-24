"""Sliding-window patterns.

A window defined by two indices expands and contracts over a sequence so that
each element is visited a constant number of times.
"""
from __future__ import annotations

from collections import Counter


def max_sum_subarray_k(nums, k):
    """Maximum sum of any contiguous subarray of size k.

    Approach: build the first window, then slide by adding the incoming element
    and dropping the outgoing one instead of recomputing the whole sum.

    Time: O(n)  Space: O(1)
    """
    if k <= 0 or k > len(nums):
        return 0
    window = sum(nums[:k])
    best = window
    for i in range(k, len(nums)):
        window += nums[i] - nums[i - k]
        best = max(best, window)
    return best


def longest_substring_without_repeat(s):
    """Length of the longest substring without repeating characters.

    Approach: grow the window on the right, and when a duplicate appears jump
    the left edge past its previous position.

    Time: O(n)  Space: O(min(n, alphabet))
    """
    last_seen = {}
    left = 0
    best = 0
    for right, ch in enumerate(s):
        if ch in last_seen and last_seen[ch] >= left:
            left = last_seen[ch] + 1
        last_seen[ch] = right
        best = max(best, right - left + 1)
    return best


def min_window_substring(s, t):
    """Smallest substring of s that contains every character of t (with counts).

    Approach: expand right until the window covers t, then contract left as far
    as possible while still valid, tracking the smallest valid window.

    Time: O(n + m)  Space: O(alphabet)
    """
    if not s or not t or len(t) > len(s):
        return ""
    need = Counter(t)
    missing = len(t)
    left = 0
    best_start, best_len = 0, float("inf")
    for right, ch in enumerate(s):
        if need[ch] > 0:
            missing -= 1
        need[ch] -= 1
        while missing == 0:
            if right - left + 1 < best_len:
                best_start, best_len = left, right - left + 1
            need[s[left]] += 1
            if need[s[left]] > 0:
                missing += 1
            left += 1
    return "" if best_len == float("inf") else s[best_start:best_start + best_len]
