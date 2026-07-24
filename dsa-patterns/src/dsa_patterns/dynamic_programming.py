"""Dynamic programming patterns.

DP solves a problem by combining answers to overlapping subproblems, caching
each subproblem once (memoization) or filling a table bottom up (tabulation).
"""
from __future__ import annotations

from functools import lru_cache
from typing import List


def fibonacci(n: int) -> int:
    """Return the nth Fibonacci number using memoization.

    Approach: cache each F(k) so the exponential recursion collapses to linear.

    Time: O(n)  Space: O(n)
    """
    @lru_cache(maxsize=None)
    def fib(k: int) -> int:
        if k < 2:
            return k
        return fib(k - 1) + fib(k - 2)

    return fib(n)


def climbing_stairs(n: int) -> int:
    """Number of distinct ways to climb n stairs taking 1 or 2 steps.

    Approach: ways(n) = ways(n-1) + ways(n-2), computed with two rolling values.

    Time: O(n)  Space: O(1)
    """
    if n <= 2:
        return n
    prev, curr = 1, 2
    for _ in range(3, n + 1):
        prev, curr = curr, prev + curr
    return curr


def coin_change(coins: List[int], amount: int) -> int:
    """Fewest coins to make amount, or -1 if impossible.

    Approach: dp[a] is the min coins for amount a; try every coin as the last one.

    Time: O(amount * len(coins))  Space: O(amount)
    """
    INF = amount + 1
    dp = [0] + [INF] * amount
    for a in range(1, amount + 1):
        for coin in coins:
            if coin <= a:
                dp[a] = min(dp[a], dp[a - coin] + 1)
    return dp[amount] if dp[amount] != INF else -1


def longest_common_subsequence(a: str, b: str) -> int:
    """Length of the longest common subsequence of two strings.

    Approach: dp[i][j] is the LCS of the first i and first j characters; extend
    on a match, otherwise carry the better neighbor.

    Time: O(n * m)  Space: O(n * m)
    """
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    return dp[n][m]


def knapsack_01(weights: List[int], values: List[int], capacity: int) -> int:
    """Maximum value fitting in a knapsack of the given capacity (each item once).

    Approach: dp[w] is the best value at capacity w; iterate capacity downward so
    each item is used at most once.

    Time: O(n * capacity)  Space: O(capacity)
    """
    dp = [0] * (capacity + 1)
    for weight, value in zip(weights, values):
        for w in range(capacity, weight - 1, -1):
            dp[w] = max(dp[w], dp[w - weight] + value)
    return dp[capacity]


def longest_increasing_subsequence(nums: List[int]) -> int:
    """Length of the longest strictly increasing subsequence.

    Approach: patience sorting; keep the smallest possible tail for each length
    and binary-search the insertion point of each number.

    Time: O(n log n)  Space: O(n)
    """
    import bisect

    tails: List[int] = []
    for value in nums:
        i = bisect.bisect_left(tails, value)
        if i == len(tails):
            tails.append(value)
        else:
            tails[i] = value
    return len(tails)
