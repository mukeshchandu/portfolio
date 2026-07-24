"""Bit manipulation patterns.

Working directly with the binary representation of integers turns some problems
into a few constant-time operations with no extra memory.
"""
from __future__ import annotations

from typing import List


def single_number(nums: List[int]) -> int:
    """Find the element that appears once while every other appears twice.

    Approach: XOR cancels equal pairs to zero, leaving only the unique value.

    Time: O(n)  Space: O(1)
    """
    result = 0
    for value in nums:
        result ^= value
    return result


def count_bits(n: int) -> List[int]:
    """Return the number of set bits for every integer from 0 to n.

    Approach: dp[i] = dp[i >> 1] + (i & 1); the count of i reuses the count of
    i with its lowest bit dropped.

    Time: O(n)  Space: O(n)
    """
    dp = [0] * (n + 1)
    for i in range(1, n + 1):
        dp[i] = dp[i >> 1] + (i & 1)
    return dp


def is_power_of_two(n: int) -> bool:
    """Return True if n is a positive power of two.

    Approach: a power of two has exactly one set bit, so n & (n - 1) clears it to
    zero.

    Time: O(1)  Space: O(1)
    """
    return n > 0 and (n & (n - 1)) == 0
