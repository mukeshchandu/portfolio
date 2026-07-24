"""Trie (prefix tree) pattern.

A trie stores strings along shared prefixes so insert, exact search and prefix
search each cost time proportional to the word length, not the dictionary size.
"""
from __future__ import annotations

from .common import TrieNode


class Trie:
    """Prefix tree supporting insert, exact search and prefix search.

    Time: O(len(word)) per operation  Space: O(total characters inserted)
    """

    def __init__(self) -> None:
        self.root = TrieNode()

    def insert(self, word: str) -> None:
        """Insert a word into the trie."""
        node = self.root
        for ch in word:
            if ch not in node.children:
                node.children[ch] = TrieNode()
            node = node.children[ch]
        node.is_word = True

    def search(self, word: str) -> bool:
        """Return True if the exact word was inserted."""
        node = self._walk(word)
        return node is not None and node.is_word

    def starts_with(self, prefix: str) -> bool:
        """Return True if any inserted word starts with prefix."""
        return self._walk(prefix) is not None

    def _walk(self, text: str):
        node = self.root
        for ch in text:
            if ch not in node.children:
                return None
            node = node.children[ch]
        return node
