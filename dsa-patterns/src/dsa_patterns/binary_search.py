"""Binary search patterns.

Binary search halves the search space each step. Beyond sorted arrays it also
applies to any monotonic predicate, as in "search on the answer".
"""
from __future__ import annotations

from typing import List


def binary_search(nums: List[int], target: int) -> int:
    """Classic binary search, return the index of target or -1.

    Approach: keep an inclusive [low, high] window and compare the midpoint.

    Time: O(log n)  Space: O(1)
    """
    low, high = 0, len(nums) - 1
    while low <= high:
        mid = (low + high) // 2
        if nums[mid] == target:
            return mid
        if nums[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1


def search_rotated(nums: List[int], target: int) -> int:
    """Search a rotated sorted array, return the index or -1.

    Approach: one half around the midpoint is always sorted; decide which and
    check whether the target lies inside it.

    Time: O(log n)  Space: O(1)
    """
    low, high = 0, len(nums) - 1
    while low <= high:
        mid = (low + high) // 2
        if nums[mid] == target:
            return mid
        if nums[low] <= nums[mid]:
            if nums[low] <= target < nums[mid]:
                high = mid - 1
            else:
                low = mid + 1
        else:
            if nums[mid] < target <= nums[high]:
                low = mid + 1
            else:
                high = mid - 1
    return -1


def find_first_last(nums: List[int], target: int) -> List[int]:
    """Return the first and last index of target, or [-1, -1].

    Approach: two boundary binary searches, one biased left and one biased right.

    Time: O(log n)  Space: O(1)
    """
    def bound(is_first: bool) -> int:
        low, high, result = 0, len(nums) - 1, -1
        while low <= high:
            mid = (low + high) // 2
            if nums[mid] == target:
                result = mid
                if is_first:
                    high = mid - 1
                else:
                    low = mid + 1
            elif nums[mid] < target:
                low = mid + 1
            else:
                high = mid - 1
        return result

    return [bound(True), bound(False)]


def koko_eating_bananas(piles: List[int], h: int) -> int:
    """Minimum eating speed to finish all piles within h hours.

    Approach: binary search on the answer (speed). A speed is feasible if the
    total hours needed is at most h, and feasibility is monotonic.

    Time: O(n log(max pile))  Space: O(1)
    """
    def hours_needed(speed: int) -> int:
        return sum((pile + speed - 1) // speed for pile in piles)

    low, high = 1, max(piles)
    while low < high:
        mid = (low + high) // 2
        if hours_needed(mid) <= h:
            high = mid
        else:
            low = mid + 1
    return low
