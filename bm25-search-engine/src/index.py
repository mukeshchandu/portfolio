"""Inverted index over a document corpus.

The index stores, for each term, the documents it appears in and the term
frequency within each document. It also keeps per-document lengths and the
raw text so that snippets can be produced at query time.
"""

import math
import os
from collections import defaultdict

from .tokenizer import tokenize


class InvertedIndex:
    def __init__(self):
        # term -> {doc_id: term_frequency}
        self.postings = defaultdict(dict)
        # doc_id -> number of tokens in the document
        self.doc_lengths = {}
        # doc_id -> raw text (for snippet generation)
        self.documents = {}
        self.num_docs = 0
        self.avg_doc_length = 0.0

    def add_document(self, doc_id, text):
        tokens = tokenize(text)
        self.documents[doc_id] = text
        self.doc_lengths[doc_id] = len(tokens)
        term_freqs = defaultdict(int)
        for token in tokens:
            term_freqs[token] += 1
        for term, freq in term_freqs.items():
            self.postings[term][doc_id] = freq

    def finalize(self):
        """Compute corpus-level statistics after all documents are added."""
        self.num_docs = len(self.doc_lengths)
        if self.num_docs:
            total = sum(self.doc_lengths.values())
            self.avg_doc_length = total / self.num_docs
        else:
            self.avg_doc_length = 0.0

    def document_frequency(self, term):
        """Number of documents that contain the term."""
        return len(self.postings.get(term, {}))

    def idf(self, term):
        """Smoothed inverse document frequency used by the TF-IDF ranker."""
        df = self.document_frequency(term)
        # Adding one keeps the value positive even for very common terms.
        return math.log((self.num_docs + 1) / (df + 1)) + 1.0

    def snippet(self, doc_id, query_terms, width=140):
        """Return a short excerpt, centered on the first query-term match."""
        text = self.documents.get(doc_id, "")
        lowered = text.lower()
        position = -1
        for term in query_terms:
            found = lowered.find(term)
            if found != -1 and (position == -1 or found < position):
                position = found
        if position == -1:
            return text[:width].strip()
        start = max(0, position - width // 2)
        end = min(len(text), start + width)
        excerpt = text[start:end].strip().replace("\n", " ")
        prefix = "..." if start > 0 else ""
        suffix = "..." if end < len(text) else ""
        return prefix + excerpt + suffix


def build_index_from_dir(corpus_dir):
    """Build an inverted index from every .txt file in a directory."""
    index = InvertedIndex()
    for name in sorted(os.listdir(corpus_dir)):
        if not name.endswith(".txt"):
            continue
        doc_id = name[:-4]
        with open(os.path.join(corpus_dir, name), "r", encoding="utf-8") as handle:
            index.add_document(doc_id, handle.read())
    index.finalize()
    return index
