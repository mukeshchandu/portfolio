# BM25 Search Engine

A from-scratch full text search engine that builds an inverted index over a
document corpus and ranks results with two classic information retrieval
models: TF-IDF cosine similarity and Okapi BM25. It ships with a self
contained corpus, a command line interface, a small web UI built on the
Python standard library, and an evaluation harness that compares the two
ranking functions.

## Overview

The project demonstrates the core building blocks of a search engine without
relying on any heavyweight search library. Documents are tokenized, indexed,
and scored entirely with code in this repository. Everything runs offline: the
corpus is built locally so there are no network downloads.

## Features

- Tokenizer with lowercasing, punctuation stripping, stopword removal, and a
  light Porter-style stemmer implemented from scratch.
- Inverted index storing per-term document frequencies, per-document lengths,
  and average document length for length normalization.
- Two ranking functions written from scratch: TF-IDF cosine similarity and
  Okapi BM25 with tunable k1 and b parameters.
- Multi-term queries returning top-k results with scores and short snippets.
- Command line interface for indexing and querying.
- Minimal web UI using only http.server (no Flask or other frameworks).
- Evaluation harness computing Precision@k and Mean Average Precision, with a
  matplotlib bar chart comparing the two rankers.

## Tech stack

- Python 3.9
- Standard library: http.server, argparse, re, math, json, collections
- matplotlib for the evaluation chart

## How to run

Generate the corpus (240 short documents across 8 topics):

```
python3 -m src.corpus_gen
```

Run a query from the command line:

```
python3 -m src.search --query "distant galaxy telescope orbit" --ranker bm25
python3 -m src.search --query "compost soil seedling harvest" --ranker tfidf --top-k 5
```

BM25 parameters are tunable:

```
python3 -m src.search --query "portfolio dividend yield" --ranker bm25 --k1 1.2 --b 0.5
```

Start the web UI and open http://localhost:8000:

```
python3 -m src.webapp
```

Run the evaluation and rebuild the chart and report:

```
python3 -m src.evaluate
```

Run the tests:

```
python3 -m unittest discover -s tests -v
```

## Results

The evaluation uses eight judged queries, one per topic, where every document
of the target topic counts as relevant. Metrics are averaged across the
queries over a corpus of 240 documents.

| Ranker | P@5 | MAP |
| --- | --- | --- |
| TF-IDF | 1.000 | 0.912 |
| BM25 | 1.000 | 0.910 |

Both rankers retrieve the top 5 results perfectly (P@5 = 1.000). They diverge
slightly deeper in the ranking, where Mean Average Precision captures the full
ordering: TF-IDF scores 0.912 and BM25 scores 0.910 on this corpus. The corpus
mixes shared vocabulary and borrowed terms across topics with wide document
length variation, so the results are not trivially separable.

![TF-IDF vs BM25 retrieval quality](results/comparison.png)

Full numbers are recorded in [results/results.md](results/results.md).

## Project structure

```
bm25-search-engine/
  src/
    tokenizer.py     tokenization and stemming
    corpus_gen.py    builds the offline document corpus
    index.py         inverted index and snippet generation
    ranking.py       TF-IDF cosine and BM25 ranking
    search.py        command line interface
    webapp.py        stdlib http.server web UI
    evaluate.py      Precision@k, MAP, and the comparison chart
  tests/
    test_tokenizer.py
    test_index.py
    test_ranking.py
  data/
    corpus/          the .txt corpus documents
    labels.json      topic label per document
  results/
    comparison.png   TF-IDF vs BM25 bar chart
    results.md       recorded metrics
  README.md
  requirements.txt
  LICENSE
```

## Possible extensions

- Add phrase queries and positional postings for proximity scoring.
- Persist the inverted index to disk so large corpora do not need reindexing.
- Add query expansion or a spelling corrector for typo tolerance.
- Support field weighting (for example, boosting title matches over body).
- Swap the synthetic corpus for a real document collection.
