"""Evaluate TF-IDF against BM25 on a small judged query set.

Relevance judgments are derived from the topic label of each generated
document: for a query aimed at a topic, every document of that topic is
considered relevant. We report Precision@k and Mean Average Precision
(MAP), then render a comparison bar chart into results/.
"""

import json
import os

import matplotlib
matplotlib.use("Agg")  # headless backend, must be set before importing pyplot
import matplotlib.pyplot as plt

from .corpus_gen import CORPUS_DIR, LABELS_PATH, generate
from .index import build_index_from_dir
from .ranking import BM25Ranker, TfIdfRanker

RESULTS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "results")

# A small, human-authored query set. Each query targets one topic; the
# relevant documents are every document carrying that topic label.
QUERIES = [
    ("distant galaxy telescope orbit", "astronomy"),
    ("roasted garlic recipe seasoning", "cooking"),
    ("portfolio dividend equity yield", "finance"),
    ("compost soil seedling harvest", "gardening"),
    ("vaccine diagnosis therapy immune", "medicine"),
    ("algorithm compiler recursion debugging", "programming"),
    ("melody harmony guitar composer", "music"),
    ("athlete tournament training championship", "sports"),
]

K = 5


def precision_at_k(ranked_ids, relevant, k):
    top = ranked_ids[:k]
    if not top:
        return 0.0
    hits = sum(1 for doc_id in top if doc_id in relevant)
    return hits / len(top)


def average_precision(ranked_ids, relevant):
    """Average precision for a single query."""
    hits = 0
    summed = 0.0
    for position, doc_id in enumerate(ranked_ids, start=1):
        if doc_id in relevant:
            hits += 1
            summed += hits / position
    if not relevant:
        return 0.0
    return summed / len(relevant)


def evaluate_ranker(ranker, labels):
    p_at_k_values = []
    ap_values = []
    for query, topic in QUERIES:
        relevant = {doc_id for doc_id, label in labels.items() if label == topic}
        ranked = ranker.search(query, top_k=len(labels))
        ranked_ids = [doc_id for doc_id, _ in ranked]
        p_at_k_values.append(precision_at_k(ranked_ids, relevant, K))
        ap_values.append(average_precision(ranked_ids, relevant))
    mean_p = sum(p_at_k_values) / len(p_at_k_values)
    mean_ap = sum(ap_values) / len(ap_values)
    return mean_p, mean_ap


def main():
    if not os.path.isdir(CORPUS_DIR) or not os.listdir(CORPUS_DIR):
        generate()
    with open(LABELS_PATH, "r", encoding="utf-8") as handle:
        labels = json.load(handle)

    index = build_index_from_dir(CORPUS_DIR)

    tfidf = TfIdfRanker(index)
    bm25 = BM25Ranker(index)

    tfidf_p, tfidf_map = evaluate_ranker(tfidf, labels)
    bm25_p, bm25_map = evaluate_ranker(bm25, labels)

    print("Evaluation over {} queries, {} documents.".format(
        len(QUERIES), index.num_docs))
    print("TF-IDF : P@{}={:.3f}  MAP={:.3f}".format(K, tfidf_p, tfidf_map))
    print("BM25   : P@{}={:.3f}  MAP={:.3f}".format(K, bm25_p, bm25_map))

    os.makedirs(RESULTS_DIR, exist_ok=True)
    _write_chart(tfidf_p, tfidf_map, bm25_p, bm25_map)
    _write_report(index, tfidf_p, tfidf_map, bm25_p, bm25_map)
    return tfidf_p, tfidf_map, bm25_p, bm25_map


def _write_chart(tfidf_p, tfidf_map, bm25_p, bm25_map):
    metrics = ["P@{}".format(K), "MAP"]
    tfidf_scores = [tfidf_p, tfidf_map]
    bm25_scores = [bm25_p, bm25_map]

    x = range(len(metrics))
    width = 0.35
    fig, ax = plt.subplots(figsize=(6, 4))
    bars1 = ax.bar([i - width / 2 for i in x], tfidf_scores, width,
                   label="TF-IDF", color="#6c8ebf")
    bars2 = ax.bar([i + width / 2 for i in x], bm25_scores, width,
                   label="BM25", color="#d79b00")
    ax.set_ylabel("Score")
    ax.set_title("TF-IDF vs BM25 retrieval quality")
    ax.set_xticks(list(x))
    ax.set_xticklabels(metrics)
    ax.set_ylim(0, 1.05)
    ax.legend()
    for bars in (bars1, bars2):
        for bar in bars:
            height = bar.get_height()
            ax.annotate("{:.3f}".format(height),
                        xy=(bar.get_x() + bar.get_width() / 2, height),
                        xytext=(0, 3), textcoords="offset points",
                        ha="center", va="bottom", fontsize=8)
    fig.tight_layout()
    out_path = os.path.join(RESULTS_DIR, "comparison.png")
    fig.savefig(out_path, dpi=120)
    plt.close(fig)
    print("Saved chart to {}".format(out_path))


def _write_report(index, tfidf_p, tfidf_map, bm25_p, bm25_map):
    lines = [
        "# Evaluation Results",
        "",
        "Comparison of TF-IDF cosine similarity and Okapi BM25 on a judged "
        "query set derived from topic labels.",
        "",
        "## Corpus",
        "",
        "- Documents: {}".format(index.num_docs),
        "- Unique terms: {}".format(len(index.postings)),
        "- Average document length: {:.1f} tokens".format(index.avg_doc_length),
        "- Queries evaluated: {}".format(len(QUERIES)),
        "",
        "## Metrics",
        "",
        "| Ranker | P@{} | MAP |".format(K),
        "| --- | --- | --- |",
        "| TF-IDF | {:.3f} | {:.3f} |".format(tfidf_p, tfidf_map),
        "| BM25 | {:.3f} | {:.3f} |".format(bm25_p, bm25_map),
        "",
        "![TF-IDF vs BM25](comparison.png)",
        "",
    ]
    out_path = os.path.join(RESULTS_DIR, "results.md")
    with open(out_path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))
    print("Saved report to {}".format(out_path))


if __name__ == "__main__":
    main()
