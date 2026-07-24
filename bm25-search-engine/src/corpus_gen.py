"""Generate a self-contained, themed document corpus.

Documents are written to data/corpus as plain text files. Each document
is built from a topic-specific vocabulary mixed with a small pool of
shared filler words, so that ranking across topics is clearly
demonstrable while remaining fully offline. Generation is seeded so the
corpus is reproducible.
"""

import json
import os
import random

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
CORPUS_DIR = os.path.join(DATA_DIR, "corpus")
LABELS_PATH = os.path.join(DATA_DIR, "labels.json")

# Each topic has a headline term set plus supporting terms. Documents are
# short paragraphs assembled from these words.
TOPICS = {
    "astronomy": {
        "core": ["telescope", "galaxy", "nebula", "orbit", "planet", "asteroid",
                 "cosmic", "starlight", "supernova", "gravity"],
        "support": ["observatory", "spectrum", "distant", "brightness", "rotation",
                    "eclipse", "comet", "lunar", "solar", "radiation"],
    },
    "cooking": {
        "core": ["recipe", "flavor", "roasted", "simmer", "seasoning", "dough",
                 "skillet", "marinade", "garlic", "caramelize"],
        "support": ["kitchen", "tender", "aroma", "batter", "whisk", "oven",
                    "sauce", "fresh", "herbs", "plating"],
    },
    "finance": {
        "core": ["portfolio", "dividend", "equity", "interest", "inflation",
                 "valuation", "liquidity", "hedge", "yield", "capital"],
        "support": ["market", "quarterly", "risk", "return", "investor",
                    "balance", "trading", "asset", "growth", "revenue"],
    },
    "gardening": {
        "core": ["compost", "seedling", "perennial", "mulch", "pruning",
                 "greenhouse", "blossom", "soil", "irrigation", "harvest"],
        "support": ["shovel", "sunlight", "watering", "fertile", "sprout",
                    "trellis", "weeds", "bloom", "planting", "roots"],
    },
    "medicine": {
        "core": ["diagnosis", "symptom", "vaccine", "antibiotic", "therapy",
                 "immune", "clinical", "dosage", "surgery", "recovery"],
        "support": ["patient", "treatment", "chronic", "infection", "physician",
                    "hospital", "prescribed", "wellness", "screening", "relief"],
    },
    "programming": {
        "core": ["algorithm", "compiler", "function", "variable", "recursion",
                 "debugging", "iterator", "runtime", "syntax", "pointer"],
        "support": ["software", "developer", "module", "testing", "refactor",
                    "memory", "interface", "library", "loop", "deployment"],
    },
    "music": {
        "core": ["melody", "rhythm", "harmony", "guitar", "composer", "orchestra",
                 "tempo", "chord", "vocalist", "improvisation"],
        "support": ["studio", "recording", "acoustic", "stage", "concert",
                    "lyrics", "album", "instrument", "performance", "sound"],
    },
    "sports": {
        "core": ["athlete", "tournament", "championship", "training", "stadium",
                 "defender", "sprint", "coaching", "referee", "endurance"],
        "support": ["match", "season", "fitness", "victory", "rival",
                    "score", "playoff", "teamwork", "injury", "record"],
    },
}

CONNECTORS = [
    "The", "A", "This", "Every", "Careful", "Modern", "Skilled", "Serious",
    "Daily", "Recent", "A good", "Any", "The best", "An experienced",
]

# Shared, topic-neutral vocabulary that appears across every topic. Because
# these words are common everywhere, they blur the boundaries between topics
# and give the two rankers something non-trivial to disagree about.
SHARED_TERMS = [
    "process", "system", "method", "detail", "example", "practice", "result",
    "quality", "balance", "pattern", "structure", "value", "effort", "design",
]

TEMPLATES = [
    "{c} approach to {a} and {b} rewards patience with {d} and {e}.",
    "{c} practitioners study {a}, {b}, and {d} before attempting {e}.",
    "Understanding {a} alongside {b} makes {d} feel natural over time.",
    "{c} guide to {a} covers {b}, {d}, and the fundamentals of {e}.",
    "Mastering {a} requires steady work on {b}, {d}, and {e}.",
    "{c} notes on {a} emphasize {b}, careful {d}, and reliable {e}.",
    "Beginners often confuse {a} with {b}, yet {d} and {e} tell them apart.",
    "When {a} meets {b}, the result depends on {d} and disciplined {e}.",
]

DOCS_PER_TOPIC = 30


def _make_document(rng, topic):
    words = TOPICS[topic]
    # Blend the topic vocabulary with shared filler and a few "borrowed"
    # terms from another topic. The borrowing creates realistic ambiguity so
    # perfect separation is not possible and the rankers can differ.
    other_topic = rng.choice([t for t in TOPICS if t != topic])
    borrowed = rng.sample(TOPICS[other_topic]["core"], 2)
    pool = words["core"] * 3 + words["support"] + SHARED_TERMS * 2 + borrowed
    sentences = []
    # Wide length variation exercises BM25's document-length normalization.
    num_sentences = rng.randint(2, 7)
    for _ in range(num_sentences):
        template = rng.choice(TEMPLATES)
        picks = rng.sample(pool, 5)
        sentence = template.format(
            c=rng.choice(CONNECTORS),
            a=picks[0], b=picks[1], d=picks[2], e=picks[3],
        )
        sentences.append(sentence)
    return " ".join(sentences)


def generate(seed=42):
    """Generate the corpus on disk and return the labels mapping."""
    os.makedirs(CORPUS_DIR, exist_ok=True)
    # Clear any previously generated documents for a clean run.
    for existing in os.listdir(CORPUS_DIR):
        if existing.endswith(".txt"):
            os.remove(os.path.join(CORPUS_DIR, existing))

    rng = random.Random(seed)
    labels = {}
    doc_index = 0
    topic_order = sorted(TOPICS.keys())
    for topic in topic_order:
        for _ in range(DOCS_PER_TOPIC):
            doc_id = "doc_{:04d}".format(doc_index)
            title = "{} note {}".format(topic.capitalize(), doc_index)
            body = _make_document(rng, topic)
            path = os.path.join(CORPUS_DIR, doc_id + ".txt")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(title + "\n" + body + "\n")
            labels[doc_id] = topic
            doc_index += 1

    with open(LABELS_PATH, "w", encoding="utf-8") as handle:
        json.dump(labels, handle, indent=2, sort_keys=True)

    return labels


if __name__ == "__main__":
    result = generate()
    print("Generated {} documents across {} topics into {}".format(
        len(result), len(TOPICS), CORPUS_DIR))
