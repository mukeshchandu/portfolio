import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.tokenizer import stem, tokenize


class TokenizerTests(unittest.TestCase):
    def test_lowercase_and_punctuation(self):
        tokens = tokenize("Hello, WORLD!! Foo-bar.", do_stem=False)
        self.assertEqual(tokens, ["hello", "world", "foo", "bar"])

    def test_stopwords_removed(self):
        tokens = tokenize("the quick brown fox and the lazy dog", do_stem=False)
        self.assertNotIn("the", tokens)
        self.assertNotIn("and", tokens)
        self.assertIn("quick", tokens)
        self.assertIn("fox", tokens)

    def test_stemming_collapses_inflections(self):
        # Plural and gerund forms should reduce to a shared stem.
        self.assertEqual(stem("running"), stem("run"))
        self.assertEqual(stem("planets"), stem("planet"))
        self.assertEqual(stem("harvested"), stem("harvest"))

    def test_empty_and_symbols(self):
        self.assertEqual(tokenize(""), [])
        self.assertEqual(tokenize("!!! ??? ..."), [])


if __name__ == "__main__":
    unittest.main()
