# Evaluation Results

Comparison of TF-IDF cosine similarity and Okapi BM25 on a judged query set derived from topic labels.

## Corpus

- Documents: 240
- Unique terms: 461
- Average document length: 41.4 tokens
- Queries evaluated: 8

## Metrics

| Ranker | P@5 | MAP |
| --- | --- | --- |
| TF-IDF | 1.000 | 0.912 |
| BM25 | 1.000 | 0.910 |

![TF-IDF vs BM25](comparison.png)
