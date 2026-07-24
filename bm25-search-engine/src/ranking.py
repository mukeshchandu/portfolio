"""Ranking functions implemented from scratch: TF-IDF cosine similarity
and Okapi BM25. Both operate on an InvertedIndex instance.
"""

import math
from collections import defaultdict

from .tokenizer import tokenize


class TfIdfRanker:
    """Classic vector-space model using TF-IDF weights and cosine similarity.

    Document norms are precomputed once so scoring a query is fast.
    """

    def __init__(self, index):
        self.index = index
        self._doc_norms = {}
        self._precompute_norms()

    def _precompute_norms(self):
        sum_squares = defaultdict(float)
        for term, postings in self.index.postings.items():
            idf = self.index.idf(term)
            for doc_id, tf in postings.items():
                weight = (1.0 + math.log(tf)) * idf
                sum_squares[doc_id] += weight * weight
        for doc_id, total in sum_squares.items():
            self._doc_norms[doc_id] = math.sqrt(total) or 1.0

    def search(self, query, top_k=10):
        query_terms = tokenize(query)
        query_tf = defaultdict(int)
        for term in query_terms:
            query_tf[term] += 1

        query_weights = {}
        for term, tf in query_tf.items():
            if term in self.index.postings:
                query_weights[term] = (1.0 + math.log(tf)) * self.index.idf(term)
        query_norm = math.sqrt(sum(w * w for w in query_weights.values())) or 1.0

        scores = defaultdict(float)
        for term, q_weight in query_weights.items():
            idf = self.index.idf(term)
            for doc_id, tf in self.index.postings[term].items():
                doc_weight = (1.0 + math.log(tf)) * idf
                scores[doc_id] += q_weight * doc_weight

        ranked = []
        for doc_id, dot in scores.items():
            cosine = dot / (query_norm * self._doc_norms[doc_id])
            ranked.append((doc_id, cosine))
        ranked.sort(key=lambda pair: (-pair[1], pair[0]))
        return ranked[:top_k]


class BM25Ranker:
    """Okapi BM25 with tunable k1 and b parameters."""

    def __init__(self, index, k1=1.5, b=0.75):
        self.index = index
        self.k1 = k1
        self.b = b

    def _idf(self, term):
        df = self.index.document_frequency(term)
        # Standard BM25 idf with a +1 to keep it non-negative.
        return math.log(1.0 + (self.index.num_docs - df + 0.5) / (df + 0.5))

    def search(self, query, top_k=10):
        query_terms = tokenize(query)
        seen = set()
        unique_terms = []
        for term in query_terms:
            if term not in seen:
                seen.add(term)
                unique_terms.append(term)

        scores = defaultdict(float)
        avgdl = self.index.avg_doc_length or 1.0
        for term in unique_terms:
            if term not in self.index.postings:
                continue
            idf = self._idf(term)
            for doc_id, tf in self.index.postings[term].items():
                dl = self.index.doc_lengths[doc_id]
                denom = tf + self.k1 * (1.0 - self.b + self.b * dl / avgdl)
                scores[doc_id] += idf * (tf * (self.k1 + 1.0)) / denom

        ranked = sorted(scores.items(), key=lambda pair: (-pair[1], pair[0]))
        return ranked[:top_k]


def format_results(index, ranked, query):
    """Attach human-readable snippets to a ranked result list."""
    query_terms = tokenize(query)
    output = []
    for doc_id, score in ranked:
        output.append({
            "doc_id": doc_id,
            "score": score,
            "snippet": index.snippet(doc_id, query_terms),
        })
    return output
