import unittest

from dsa_patterns.hashing import group_anagrams, subarray_sum_equals_k, top_k_frequent


class TestGroupAnagrams(unittest.TestCase):
    def _normalize(self, groups):
        return sorted(sorted(g) for g in groups)

    def test_example(self):
        result = group_anagrams(["eat", "tea", "tan", "ate", "nat", "bat"])
        expected = [["ate", "eat", "tea"], ["bat"], ["nat", "tan"]]
        self.assertEqual(self._normalize(result), self._normalize(expected))

    def test_empty_string(self):
        result = group_anagrams([""])
        self.assertEqual(result, [[""]])

    def test_single(self):
        result = group_anagrams(["a"])
        self.assertEqual(result, [["a"]])


class TestTopKFrequent(unittest.TestCase):
    def test_example(self):
        self.assertEqual(sorted(top_k_frequent([1, 1, 1, 2, 2, 3], 2)), [1, 2])

    def test_single(self):
        self.assertEqual(top_k_frequent([1], 1), [1])

    def test_all_unique(self):
        self.assertEqual(sorted(top_k_frequent([5, 6, 7], 3)), [5, 6, 7])


class TestSubarraySumEqualsK(unittest.TestCase):
    def test_example(self):
        self.assertEqual(subarray_sum_equals_k([1, 1, 1], 2), 2)

    def test_with_target_3(self):
        self.assertEqual(subarray_sum_equals_k([1, 2, 3], 3), 2)

    def test_negatives(self):
        self.assertEqual(subarray_sum_equals_k([1, -1, 0], 0), 3)

    def test_no_subarray(self):
        self.assertEqual(subarray_sum_equals_k([1, 2, 3], 100), 0)


if __name__ == "__main__":
    unittest.main()
