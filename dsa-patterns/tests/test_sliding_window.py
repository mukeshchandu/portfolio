import unittest

from dsa_patterns.sliding_window import (
    longest_substring_without_repeat,
    max_sum_subarray_k,
    min_window_substring,
)


class TestMaxSumSubarrayK(unittest.TestCase):
    def test_example(self):
        self.assertEqual(max_sum_subarray_k([2, 1, 5, 1, 3, 2], 3), 9)

    def test_full_array(self):
        self.assertEqual(max_sum_subarray_k([1, 2, 3], 3), 6)

    def test_k_too_big(self):
        self.assertEqual(max_sum_subarray_k([1, 2], 5), 0)

    def test_negatives(self):
        self.assertEqual(max_sum_subarray_k([-1, -2, -3, -4], 2), -3)


class TestLongestSubstringWithoutRepeat(unittest.TestCase):
    def test_example(self):
        self.assertEqual(longest_substring_without_repeat("abcabcbb"), 3)

    def test_all_same(self):
        self.assertEqual(longest_substring_without_repeat("bbbb"), 1)

    def test_empty(self):
        self.assertEqual(longest_substring_without_repeat(""), 0)

    def test_pwwkew(self):
        self.assertEqual(longest_substring_without_repeat("pwwkew"), 3)


class TestMinWindowSubstring(unittest.TestCase):
    def test_example(self):
        self.assertEqual(min_window_substring("ADOBECODEBANC", "ABC"), "BANC")

    def test_single(self):
        self.assertEqual(min_window_substring("a", "a"), "a")

    def test_impossible(self):
        self.assertEqual(min_window_substring("a", "aa"), "")

    def test_empty_inputs(self):
        self.assertEqual(min_window_substring("", "a"), "")


if __name__ == "__main__":
    unittest.main()
