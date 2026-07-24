import unittest

from dsa_patterns.trie import Trie


class TestTrie(unittest.TestCase):
    def setUp(self):
        self.trie = Trie()
        self.trie.insert("apple")

    def test_search_exact(self):
        self.assertTrue(self.trie.search("apple"))

    def test_search_missing(self):
        self.assertFalse(self.trie.search("app"))

    def test_starts_with(self):
        self.assertTrue(self.trie.starts_with("app"))

    def test_prefix_missing(self):
        self.assertFalse(self.trie.starts_with("apx"))

    def test_insert_prefix_then_search(self):
        self.trie.insert("app")
        self.assertTrue(self.trie.search("app"))
        self.assertTrue(self.trie.starts_with("app"))

    def test_empty_trie(self):
        empty = Trie()
        self.assertFalse(empty.search("a"))
        self.assertFalse(empty.starts_with("a"))


if __name__ == "__main__":
    unittest.main()
