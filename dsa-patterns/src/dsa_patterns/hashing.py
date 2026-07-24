"""Hashing patterns.

Hash maps trade space for time, turning membership and grouping questions into
average O(1) lookups.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from typing import List


def group_anagrams(words: List[str]) -> List[List[str]]:
    """Group words that are anagrams of each other.

    Approach: use the sorted characters of each word as a canonical key so all
    anagrams collide into the same bucket.

    Time: O(n * k log k)  Space: O(n * k)
    """
    buckets = defaultdict(list)
    for word in words:
        key = "".join(sorted(word))
        buckets[key].append(word)
    return [group for group in buckets.values()]


def top_k_frequent(nums: List[int], k: int) -> List[int]:
    """Return the k most frequent elements.

    Approach: count frequencies, then bucket by frequency and read buckets from
    high to low, which avoids a heap and stays linear.

    Time: O(n)  Space: O(n)
    """
    counts = Counter(nums)
    buckets: List[List[int]] = [[] for _ in range(len(nums) + 1)]
    for value, freq in counts.items():
        buckets[freq].append(value)
    result: List[int] = []
    for freq in range(len(buckets) - 1, 0, -1):
        for value in buckets[freq]:
            result.append(value)
            if len(result) == k:
                return result
    return result


def subarray_sum_equals_k(nums: List[int], k: int) -> int:
    """Count contiguous subarrays whose sum equals k.

    Approach: track running prefix sums and, for each index, look up how many
    earlier prefixes equal running_sum - k.

    Time: O(n)  Space: O(n)
    """
    seen = defaultdict(int)
    seen[0] = 1
    running = 0
    count = 0
    for value in nums:
        running += value
        count += seen[running - k]
        seen[running] += 1
    return count
