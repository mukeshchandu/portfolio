import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.index import InvertedIndex
from src.ranking import BM25Ranker, TfIdfRanker


class RankingTests(unittest.TestCase):
    def _build(self):
        index = InvertedIndex()
        # d1 contains all query terms, d2 only one, d3 none.
        index.add_document("d1", "quantum physics explains particle behavior clearly")
        index.add_document("d2", "physics is taught in many schools worldwide")
        index.add_document("d3", "the chef prepared a wonderful dinner tonight")
        index.finalize()
        return index

    def test_bm25_ranks_full_match_first(self):
        index = self._build()
        ranker = BM25Ranker(index)
        ranked = ranker.search("quantum physics particle")
        self.assertTrue(ranked)
        self.assertEqual(ranked[0][0], "d1")
        returned = [doc_id for doc_id, _ in ranked]
        self.assertNotIn("d3", returned)

    def test_tfidf_ranks_full_match_first(self):
        index = self._build()
        ranker = TfIdfRanker(index)
        ranked = ranker.search("quantum physics particle")
        self.assertTrue(ranked)
        self.assertEqual(ranked[0][0], "d1")

    def test_scores_are_descending(self):
        index = self._build()
        for ranker in (BM25Ranker(index), TfIdfRanker(index)):
            ranked = ranker.search("physics particle quantum")
            scores = [score for _, score in ranked]
            self.assertEqual(scores, sorted(scores, reverse=True))

    def test_top_k_limit(self):
        index = self._build()
        ranker = BM25Ranker(index)
        ranked = ranker.search("physics", top_k=1)
        self.assertLessEqual(len(ranked), 1)


if __name__ == "__main__":
    unittest.main()
