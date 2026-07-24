"""Command line interface for the search engine.

Usage examples:
    python3 -m src.search --build
    python3 -m src.search --query "distant galaxy telescope" --ranker bm25
    python3 -m src.search --query "compost soil harvest" --ranker tfidf --top-k 5
"""

import argparse
import os

from .corpus_gen import CORPUS_DIR, generate
from .index import build_index_from_dir
from .ranking import BM25Ranker, TfIdfRanker, format_results


def _ensure_corpus():
    if not os.path.isdir(CORPUS_DIR) or not os.listdir(CORPUS_DIR):
        print("Corpus not found, generating it now...")
        generate()


def run_query(index, query, ranker_name, top_k, k1, b):
    if ranker_name == "tfidf":
        ranker = TfIdfRanker(index)
    else:
        ranker = BM25Ranker(index, k1=k1, b=b)
    ranked = ranker.search(query, top_k=top_k)
    return format_results(index, ranked, query)


def main():
    parser = argparse.ArgumentParser(description="TF-IDF and BM25 search engine")
    parser.add_argument("--build", action="store_true",
                        help="regenerate the corpus before searching")
    parser.add_argument("--query", type=str, help="search query text")
    parser.add_argument("--ranker", choices=["tfidf", "bm25"], default="bm25")
    parser.add_argument("--top-k", type=int, default=10)
    parser.add_argument("--k1", type=float, default=1.5)
    parser.add_argument("--b", type=float, default=0.75)
    args = parser.parse_args()

    if args.build:
        generate()
        print("Corpus generated.")

    _ensure_corpus()
    index = build_index_from_dir(CORPUS_DIR)
    print("Indexed {} documents, {} unique terms, average length {:.1f} tokens.".format(
        index.num_docs, len(index.postings), index.avg_doc_length))

    if not args.query:
        print("No query provided. Use --query to search.")
        return

    results = run_query(index, args.query, args.ranker, args.top_k, args.k1, args.b)
    print("\nTop {} results for '{}' using {}:\n".format(
        len(results), args.query, args.ranker))
    for rank, item in enumerate(results, start=1):
        print("{:>2}. {}  score={:.4f}".format(rank, item["doc_id"], item["score"]))
        print("    {}".format(item["snippet"]))


if __name__ == "__main__":
    main()
