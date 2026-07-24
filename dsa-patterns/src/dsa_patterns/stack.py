"""Stack patterns.

A stack shines when the answer for the current element depends on the most
recent unresolved element, as in matching brackets or monotonic scans.
"""
from __future__ import annotations

from typing import List


def valid_parentheses(s: str) -> bool:
    """Return True if every bracket is closed by the correct type in order.

    Approach: push opening brackets, and on a closing bracket check that the top
    of the stack is its matching opener.

    Time: O(n)  Space: O(n)
    """
    pairs = {")": "(", "]": "[", "}": "{"}
    stack: List[str] = []
    for ch in s:
        if ch in pairs:
            if not stack or stack[-1] != pairs[ch]:
                return False
            stack.pop()
        else:
            stack.append(ch)
    return not stack


class MinStack:
    """Stack supporting push, pop, top and getMin in O(1).

    Approach: keep an auxiliary stack of running minima alongside the values.

    Time: O(1) per operation  Space: O(n)
    """

    def __init__(self) -> None:
        self._data: List[int] = []
        self._mins: List[int] = []

    def push(self, val: int) -> None:
        self._data.append(val)
        self._mins.append(val if not self._mins else min(val, self._mins[-1]))

    def pop(self) -> None:
        self._data.pop()
        self._mins.pop()

    def top(self) -> int:
        return self._data[-1]

    def get_min(self) -> int:
        return self._mins[-1]


def daily_temperatures(temperatures: List[int]) -> List[int]:
    """For each day, how many days until a warmer temperature.

    Approach: a monotonic decreasing stack of indices; when a warmer day comes
    it resolves all cooler days still waiting on the stack.

    Time: O(n)  Space: O(n)
    """
    answer = [0] * len(temperatures)
    stack: List[int] = []
    for i, temp in enumerate(temperatures):
        while stack and temperatures[stack[-1]] < temp:
            j = stack.pop()
            answer[j] = i - j
        stack.append(i)
    return answer


def largest_rectangle_histogram(heights: List[int]) -> int:
    """Area of the largest rectangle that fits under a histogram.

    Approach: a monotonic increasing stack of indices; when a shorter bar
    appears, pop taller bars and compute the rectangle each can form.

    Time: O(n)  Space: O(n)
    """
    stack: List[int] = []
    best = 0
    extended = heights + [0]
    for i, h in enumerate(extended):
        start = i
        while stack and stack[-1][1] > h:
            index, height = stack.pop()
            best = max(best, height * (i - index))
            start = index
        stack.append((start, h))
    return best
