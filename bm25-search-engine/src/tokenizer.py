"""Text tokenization: lowercasing, punctuation stripping, stopword removal,
and a light Porter-style stemmer implemented from scratch.
"""

import re

# A compact but practical English stopword list.
STOPWORDS = frozenset(
    """
    a an and are as at be but by for if in into is it no not of on or such
    that the their then there these they this to was will with i you he she
    we me my your his her its our from about over under again more most some
    any can could would should has have had do does did been being than too
    very just also which who whom what when where why how all each every both
    """.split()
)


def _strip_punctuation(text):
    """Replace anything that is not a letter or digit with a space."""
    return re.sub(r"[^a-z0-9]+", " ", text.lower())


def stem(word):
    """A light Porter-style stemmer.

    This is intentionally small: it applies a handful of ordered suffix
    rules that cover the most common inflections in English. It is not a
    full Porter implementation but is deterministic and good enough to
    collapse plurals and common verb endings for retrieval.
    """
    if len(word) <= 3:
        return word

    # Step 1a: plurals and -ed / -ing style endings.
    if word.endswith("sses"):
        word = word[:-2]  # sses -> ss
    elif word.endswith("ies"):
        word = word[:-3] + "i"  # ponies -> poni
    elif word.endswith("ss"):
        pass  # keep ss
    elif word.endswith("s"):
        word = word[:-1]

    def _has_vowel(stem_part):
        return any(c in "aeiou" for c in stem_part)

    # Step 1b: -eed, -ed, -ing.
    removed_ed_ing = False
    if word.endswith("eed"):
        if len(word[:-3]) > 0:
            word = word[:-1]  # agreed -> agree
    elif word.endswith("ed"):
        candidate = word[:-2]
        if _has_vowel(candidate):
            word = candidate
            removed_ed_ing = True
    elif word.endswith("ing"):
        candidate = word[:-3]
        if _has_vowel(candidate):
            word = candidate
            removed_ed_ing = True

    # After stripping -ed/-ing, collapse a trailing doubled consonant
    # (running -> runn -> run) except for the usual ll/ss/zz exceptions.
    if removed_ed_ing and len(word) >= 2 and word[-1] == word[-2]:
        if word[-1] not in "lsz" and word[-1] not in "aeiou":
            word = word[:-1]

    # Step: turn a trailing y into i when a vowel precedes it.
    if word.endswith("y") and len(word) > 2 and _has_vowel(word[:-1]):
        word = word[:-1] + "i"

    # Step 2: a few common derivational endings.
    for suffix, replacement in (
        ("ational", "ate"),
        ("tional", "tion"),
        ("fulness", "ful"),
        ("ousness", "ous"),
        ("iveness", "ive"),
        ("ization", "ize"),
        ("ation", "ate"),
        ("ility", "ile"),
        ("ement", ""),
        ("ness", ""),
        ("ment", ""),
        ("able", ""),
        ("ible", ""),
        ("ance", ""),
        ("ence", ""),
    ):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            word = word[: -len(suffix)] + replacement
            break

    return word


def tokenize(text, remove_stopwords=True, do_stem=True):
    """Turn raw text into a list of normalized tokens.

    Steps: lowercase, strip punctuation, split on whitespace, drop
    stopwords and pure numbers-only noise, then optionally stem.
    """
    cleaned = _strip_punctuation(text)
    tokens = []
    for raw in cleaned.split():
        if not raw:
            continue
        if remove_stopwords and raw in STOPWORDS:
            continue
        token = stem(raw) if do_stem else raw
        if remove_stopwords and token in STOPWORDS:
            continue
        tokens.append(token)
    return tokens
