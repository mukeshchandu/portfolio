# dsa-patterns

A well-organized, interview-focused collection of data structures and algorithms
solutions grouped by the pattern that solves them. Every solution carries a
docstring with the problem statement, the approach, and its time and space
complexity, and every solution is backed by unit tests.

## Overview

When you prepare for coding interviews, the useful unit of knowledge is not the
individual problem but the pattern behind it. Once you recognize that a question
is really a sliding window, a monotonic stack, or a shortest-path search, the
implementation follows quickly. This repository organizes classic problems by
pattern so the shared shape of each group is easy to see and revisit.

The code targets Python 3.9 and depends only on the standard library. There is
nothing to install to run the solutions or the tests.

## Features

- 54 classic problems across 14 patterns, each in its own pattern module.
- A single `common` module with reusable data structures: `ListNode`,
  `TreeNode`, `TrieNode`, and a union-find `DSU`, plus small helpers for
  building and flattening linked lists and trees in tests.
- Every function documents its approach and its Big-O time and space cost.
- A comprehensive `unittest` suite with 164 tests covering normal, boundary,
  and edge cases. The full suite passes.
- Standard library only. No third-party runtime or test dependencies.

## How to run the tests

From the repository root:

```bash
python3 -m unittest discover -s tests -t . -p "test_*.py"
```

For verbose output that lists each test:

```bash
python3 -m unittest discover -s tests -t . -p "test_*.py" -v
```

Expected result: `Ran 164 tests` and `OK`.

## Problem index

Complexities use `n` for input size unless a symbol is defined in the row.

| Pattern | Problem | Time | Space |
| --- | --- | --- | --- |
| arrays_two_pointers | Two sum (sorted input) | O(n) | O(1) |
| arrays_two_pointers | Container with most water | O(n) | O(1) |
| arrays_two_pointers | Trapping rain water | O(n) | O(1) |
| arrays_two_pointers | Remove duplicates from sorted array | O(n) | O(1) |
| sliding_window | Max sum subarray of size k | O(n) | O(1) |
| sliding_window | Longest substring without repeating characters | O(n) | O(min(n, alphabet)) |
| sliding_window | Minimum window substring | O(n + m) | O(alphabet) |
| hashing | Group anagrams | O(n k log k) | O(n k) |
| hashing | Top k frequent elements | O(n) | O(n) |
| hashing | Subarray sum equals k | O(n) | O(n) |
| stack | Valid parentheses | O(n) | O(n) |
| stack | Min stack | O(1) per op | O(n) |
| stack | Daily temperatures | O(n) | O(n) |
| stack | Largest rectangle in histogram | O(n) | O(n) |
| linked_list | Reverse a linked list | O(n) | O(1) |
| linked_list | Detect cycle (Floyd) | O(n) | O(1) |
| linked_list | Merge two sorted lists | O(n + m) | O(1) |
| linked_list | Remove nth node from end | O(n) | O(1) |
| binary_search | Classic binary search | O(log n) | O(1) |
| binary_search | Search in rotated sorted array | O(log n) | O(1) |
| binary_search | Find first and last position | O(log n) | O(1) |
| binary_search | Koko eating bananas | O(n log max) | O(1) |
| trees | BFS level order traversal | O(n) | O(n) |
| trees | DFS in-order traversal | O(n) | O(h) |
| trees | DFS pre-order traversal | O(n) | O(h) |
| trees | DFS post-order traversal | O(n) | O(h) |
| trees | Maximum depth | O(n) | O(h) |
| trees | Validate binary search tree | O(n) | O(h) |
| trees | Lowest common ancestor | O(n) | O(h) |
| graphs | Breadth-first search | O(V + E) | O(V) |
| graphs | Depth-first search | O(V + E) | O(V) |
| graphs | Number of islands | O(rc) | O(rc) |
| graphs | Topological sort (Kahn) | O(V + E) | O(V + E) |
| graphs | Dijkstra shortest paths | O((V + E) log V) | O(V) |
| graphs | Connected components (union-find) | O(V + E alpha(V)) | O(V) |
| heaps | Kth largest element | O(n log k) | O(k) |
| heaps | Top k frequent elements | O(n log k) | O(n) |
| heaps | Merge k sorted lists | O(N log k) | O(k) |
| backtracking | Subsets (power set) | O(n 2^n) | O(n) |
| backtracking | Permutations | O(n n!) | O(n) |
| backtracking | Combination sum | exponential | O(target) |
| backtracking | N-Queens count | O(n!) | O(n) |
| dynamic_programming | Fibonacci (memoized) | O(n) | O(n) |
| dynamic_programming | Climbing stairs | O(n) | O(1) |
| dynamic_programming | Coin change (fewest coins) | O(n amount) | O(amount) |
| dynamic_programming | Longest common subsequence | O(n m) | O(n m) |
| dynamic_programming | 0/1 knapsack | O(n capacity) | O(capacity) |
| dynamic_programming | Longest increasing subsequence | O(n log n) | O(n) |
| greedy | Jump game | O(n) | O(1) |
| greedy | Merge intervals | O(n log n) | O(n) |
| trie | Trie insert / search / startsWith | O(len) per op | O(total chars) |
| bit_manipulation | Single number | O(n) | O(1) |
| bit_manipulation | Counting bits | O(n) | O(n) |
| bit_manipulation | Power of two | O(1) | O(1) |

## Complexity cheat-sheet

A quick way to remember why each pattern is efficient:

- Two pointers and sliding window: one linear pass, constant or small extra
  space, by never re-scanning what a pointer already passed.
- Hashing: trade O(n) space for average O(1) lookups to avoid nested loops.
- Monotonic stack: each element is pushed and popped once, so O(n) overall.
- Binary search: halve the search space every step for O(log n), including
  "search on the answer" problems such as Koko eating bananas.
- Tree and graph traversals: visit every node and edge once, so O(V + E).
- Heaps: O(log k) per operation to keep only the k extremes in view.
- Backtracking: explores a decision tree, so cost grows with the number of
  candidates (factorial or exponential), pruned as early as possible.
- Dynamic programming: cache overlapping subproblems so each is solved once.

## Project structure

```
dsa-patterns/
  src/
    dsa_patterns/
      __init__.py
      common.py                 # ListNode, TreeNode, TrieNode, DSU, helpers
      arrays_two_pointers.py
      sliding_window.py
      hashing.py
      stack.py
      linked_list.py
      binary_search.py
      trees.py
      graphs.py
      heaps.py
      backtracking.py
      dynamic_programming.py
      greedy.py
      trie.py
      bit_manipulation.py
  tests/
    __init__.py                 # makes the src layout importable
    test_arrays_two_pointers.py
    test_sliding_window.py
    test_hashing.py
    test_stack.py
    test_linked_list.py
    test_binary_search.py
    test_trees.py
    test_graphs.py
    test_heaps.py
    test_backtracking.py
    test_dynamic_programming.py
    test_greedy.py
    test_trie.py
    test_bit_manipulation.py
  README.md
  requirements.txt
  .gitignore
  LICENSE
```

## Notes

- Solutions favor clarity over cleverness. Where an interview would expect the
  optimal approach (for example the two-pointer trapping rain water or the
  O(n log n) longest increasing subsequence), that is the version implemented,
  with the reasoning in the docstring.
- The `tests/__init__.py` file adds `src/` to the import path during test
  discovery, which is why the tests run without any packaging or install step.
- Complexity notation uses `V` and `E` for graph vertices and edges, `h` for
  tree height, `r` and `c` for grid rows and columns, `k` for the size limit in
  top-k style problems, and `N` for the total element count across several
  inputs (as in merge k sorted lists).
