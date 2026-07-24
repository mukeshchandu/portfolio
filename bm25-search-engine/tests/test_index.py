import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.index import InvertedIndex


class IndexTests(unittest.TestCase):
    def _build(self):
        index = InvertedIndex()
        index.add_document("d1", "the cat sat on the mat")
        index.add_document("d2", "the dog chased the cat cat")
        index.add_document("d3", "birds fly high")
        index.finalize()
        return index

    def test_document_count_and_lengths(self):
        index = self._build()
        self.assertEqual(index.num_docs, 3)
        # "the", "on" are stopwords, so d1 keeps cat, sat, mat.
        self.assertEqual(index.doc_lengths["d1"], 3)

    def test_term_frequencies(self):
        index = self._build()
        # "cat" stems to "cat" and appears twice in d2.
        self.assertEqual(index.postings["cat"]["d2"], 2)
        self.assertEqual(index.postings["cat"]["d1"], 1)

    def test_document_frequency(self):
        index = self._build()
        self.assertEqual(index.document_frequency("cat"), 2)
        self.assertEqual(index.document_frequency("dog"), 1)
        self.assertEqual(index.document_frequency("missing"), 0)

    def test_average_length(self):
        index = self._build()
        total = sum(index.doc_lengths.values())
        self.assertAlmostEqual(index.avg_doc_length, total / 3)


if __name__ == "__main__":
    unittest.main()
