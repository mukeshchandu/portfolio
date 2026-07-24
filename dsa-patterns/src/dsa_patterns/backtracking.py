"""Backtracking patterns.

Backtracking builds candidates incrementally and abandons a partial candidate
the moment it cannot lead to a valid solution, exploring a decision tree.
"""
from __future__ import annotations

from typing import List


def subsets(nums: List[int]) -> List[List[int]]:
    """Generate all subsets (the power set) of a list of distinct numbers.

    Approach: at each index decide to include or skip that element, recording the
    running path at every node of the decision tree.

    Time: O(n * 2^n)  Space: O(n) recursion depth
    """
    result: List[List[int]] = []

    def build(start: int, path: List[int]) -> None:
        result.append(path[:])
        for i in range(start, len(nums)):
            path.append(nums[i])
            build(i + 1, path)
            path.pop()

    build(0, [])
    return result


def permutations(nums: List[int]) -> List[List[int]]:
    """Generate all permutations of a list of distinct numbers.

    Approach: track which elements are used; extend the path with each unused
    element, recurse, then undo the choice.

    Time: O(n * n!)  Space: O(n)
    """
    result: List[List[int]] = []
    used = [False] * len(nums)

    def build(path: List[int]) -> None:
        if len(path) == len(nums):
            result.append(path[:])
            return
        for i in range(len(nums)):
            if used[i]:
                continue
            used[i] = True
            path.append(nums[i])
            build(path)
            path.pop()
            used[i] = False

    build([])
    return result


def combination_sum(candidates: List[int], target: int) -> List[List[int]]:
    """All unique combinations that sum to target; numbers may be reused.

    Approach: recurse from a start index (allowing reuse of the same index) and
    prune once the remaining target goes negative.

    Time: exponential in target/candidate size  Space: O(target)
    """
    result: List[List[int]] = []
    candidates = sorted(candidates)

    def build(start: int, remaining: int, path: List[int]) -> None:
        if remaining == 0:
            result.append(path[:])
            return
        for i in range(start, len(candidates)):
            if candidates[i] > remaining:
                break
            path.append(candidates[i])
            build(i, remaining - candidates[i], path)
            path.pop()

    build(0, target, [])
    return result


def solve_n_queens(n: int) -> int:
    """Count distinct solutions to the N-Queens puzzle.

    Approach: place one queen per row, tracking attacked columns and both
    diagonals as sets so conflicts are rejected in O(1).

    Time: O(n!)  Space: O(n)
    """
    cols = set()
    diag = set()
    anti = set()
    count = 0

    def place(row: int) -> None:
        nonlocal count
        if row == n:
            count += 1
            return
        for col in range(n):
            if col in cols or (row - col) in diag or (row + col) in anti:
                continue
            cols.add(col)
            diag.add(row - col)
            anti.add(row + col)
            place(row + 1)
            cols.remove(col)
            diag.remove(row - col)
            anti.remove(row + col)

    place(0)
    return count
