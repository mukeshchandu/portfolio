"""Two-pointer patterns over arrays.

The two-pointer technique walks two indices toward or away from each other to
turn many brute-force O(n^2) scans into a single linear pass.
"""
from __future__ import annotations

from typing import List


def two_sum_sorted(numbers: List[int], target: int) -> List[int]:
    """Find two numbers in a sorted array that add up to target.

    Approach: start one pointer at each end. If the sum is too small move the
    left pointer right, if too big move the right pointer left.
    Returns 1-based indices, or an empty list when no pair exists.

    Time: O(n)  Space: O(1)
    """
    left, right = 0, len(numbers) - 1
    while left < right:
        total = numbers[left] + numbers[right]
        if total == target:
            return [left + 1, right + 1]
        if total < target:
            left += 1
        else:
            right -= 1
    return []


def container_with_most_water(height: List[int]) -> int:
    """Return the maximum water area between two vertical lines.

    Approach: widest container first, then move the shorter wall inward because
    the shorter wall is the limiting factor for area.

    Time: O(n)  Space: O(1)
    """
    left, right = 0, len(height) - 1
    best = 0
    while left < right:
        width = right - left
        best = max(best, width * min(height[left], height[right]))
        if height[left] < height[right]:
            left += 1
        else:
            right -= 1
    return best


def trapping_rain_water(height: List[int]) -> int:
    """Compute total trapped rainwater over an elevation map.

    Approach: two pointers tracking the running max wall from each side. Water
    above a bar is bounded by the smaller of the two side maxima.

    Time: O(n)  Space: O(1)
    """
    if not height:
        return 0
    left, right = 0, len(height) - 1
    left_max, right_max = height[left], height[right]
    total = 0
    while left < right:
        if left_max < right_max:
            left += 1
            left_max = max(left_max, height[left])
            total += left_max - height[left]
        else:
            right -= 1
            right_max = max(right_max, height[right])
            total += right_max - height[right]
    return total


def remove_duplicates(nums: List[int]) -> int:
    """Remove duplicates in place from a sorted array, return new length.

    Approach: a slow write pointer keeps the last unique value, a fast read
    pointer scans ahead and copies forward only new values.

    Time: O(n)  Space: O(1)
    """
    if not nums:
        return 0
    write = 1
    for read in range(1, len(nums)):
        if nums[read] != nums[write - 1]:
            nums[write] = nums[read]
            write += 1
    return write
