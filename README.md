# MSCS-532 Assignment 3: Algorithm Efficiency and Scalability

Randomized Quicksort and a chaining hash table, with an empirical study of how
each performs across inputs and how the load factor affects hashing.

## Files
- randomized_quicksort.py - Randomized Quicksort (random pivot) and a deterministic version (first-element pivot), with edge-case tests.
- hash_table_chaining.py - Hash table with chaining, a universal hash function, insert/search/delete, and dynamic resizing.
- benchmark.py - Runs both experiments and writes the CSVs and figures.

## Requirements
Python 3.9+ and matplotlib (only for benchmark.py):
    pip install matplotlib
On macOS with Homebrew Python: pip install matplotlib --break-system-packages

## How to run
    python randomized_quicksort.py     # edge-case correctness checks
    python hash_table_chaining.py      # hash table self-test
    python benchmark.py                # runs both benchmarks (~1-3 min)

benchmark.py writes: quicksort_results.csv, quicksort_timing.png,
hashtable_results.csv, hashtable_loadfactor.png

## Summary of findings
Randomized Quicksort runs in O(n log n) on average because a random pivot usually
splits the array well. In the tests it stayed fast on every input, while the
deterministic first-element pivot dropped to its O(n^2) worst case on sorted and
reverse-sorted arrays (about 100x and 190x slower at n = 10,000). Arrays with many
duplicates slow both versions, a limit of two-way partitioning.

Hashing with chaining runs in O(1 + alpha) per operation, where alpha = n/m is the
load factor. Doubling the table when it fills keeps alpha bounded and operations
close to O(1): with resizing on, the load factor stayed near 0.5 and search time
stayed low, while a fixed-size table's load factor climbed toward 98 and its search
time rose with it.
