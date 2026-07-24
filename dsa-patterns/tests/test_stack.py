import unittest

from dsa_patterns.stack import (
    MinStack,
    daily_temperatures,
    largest_rectangle_histogram,
    valid_parentheses,
)


class TestValidParentheses(unittest.TestCase):
    def test_valid(self):
        self.assertTrue(valid_parentheses("()[]{}"))

    def test_nested(self):
        self.assertTrue(valid_parentheses("{[()]}"))

    def test_invalid_order(self):
        self.assertFalse(valid_parentheses("(]"))

    def test_unclosed(self):
        self.assertFalse(valid_parentheses("((("))

    def test_empty(self):
        self.assertTrue(valid_parentheses(""))


class TestMinStack(unittest.TestCase):
    def test_operations(self):
        s = MinStack()
        s.push(-2)
        s.push(0)
        s.push(-3)
        self.assertEqual(s.get_min(), -3)
        s.pop()
        self.assertEqual(s.top(), 0)
        self.assertEqual(s.get_min(), -2)

    def test_single(self):
        s = MinStack()
        s.push(42)
        self.assertEqual(s.get_min(), 42)
        self.assertEqual(s.top(), 42)


class TestDailyTemperatures(unittest.TestCase):
    def test_example(self):
        self.assertEqual(
            daily_temperatures([73, 74, 75, 71, 69, 72, 76, 73]),
            [1, 1, 4, 2, 1, 1, 0, 0],
        )

    def test_monotonic_increasing(self):
        self.assertEqual(daily_temperatures([30, 40, 50, 60]), [1, 1, 1, 0])

    def test_monotonic_decreasing(self):
        self.assertEqual(daily_temperatures([60, 50, 40]), [0, 0, 0])


class TestLargestRectangleHistogram(unittest.TestCase):
    def test_example(self):
        self.assertEqual(largest_rectangle_histogram([2, 1, 5, 6, 2, 3]), 10)

    def test_single(self):
        self.assertEqual(largest_rectangle_histogram([4]), 4)

    def test_uniform(self):
        self.assertEqual(largest_rectangle_histogram([3, 3, 3]), 9)

    def test_empty(self):
        self.assertEqual(largest_rectangle_histogram([]), 0)


if __name__ == "__main__":
    unittest.main()
