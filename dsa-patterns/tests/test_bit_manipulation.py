import unittest

from dsa_patterns.bit_manipulation import count_bits, is_power_of_two, single_number


class TestSingleNumber(unittest.TestCase):
    def test_example(self):
        self.assertEqual(single_number([2, 2, 1]), 1)

    def test_longer(self):
        self.assertEqual(single_number([4, 1, 2, 1, 2]), 4)

    def test_single(self):
        self.assertEqual(single_number([99]), 99)


class TestCountBits(unittest.TestCase):
    def test_example(self):
        self.assertEqual(count_bits(5), [0, 1, 1, 2, 1, 2])

    def test_zero(self):
        self.assertEqual(count_bits(0), [0])

    def test_two(self):
        self.assertEqual(count_bits(2), [0, 1, 1])


class TestIsPowerOfTwo(unittest.TestCase):
    def test_powers(self):
        for n in [1, 2, 4, 8, 16, 1024]:
            self.assertTrue(is_power_of_two(n))

    def test_non_powers(self):
        for n in [0, 3, 5, 6, 12, -2]:
            self.assertFalse(is_power_of_two(n))


if __name__ == "__main__":
    unittest.main()
