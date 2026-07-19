"""
randomized_quicksort.py

MSCS-532 Assignment 3, Part 1.

Two quicksort variants:
  - randomized_quicksort:   pivot chosen uniformly at random from the subarray
  - deterministic_quicksort: pivot is always the FIRST element of the subarray

Both sort in place. After partitioning, each recurses into the SMALLER partition
and loops on the larger one (tail-call elimination). This bounds the recursion
depth to O(log n) even in the worst case, so a quadratic run shows up as slow
runtime rather than a Python RecursionError.
"""

import random


def _partition_last(arr, low, high):
    """Lomuto partition using arr[high] as the pivot. Returns the pivot's
    final index. Elements <= pivot end up on its left, the rest on its right."""
    pivot = arr[high]
    i = low - 1
    for j in range(low, high):
        if arr[j] <= pivot:
            i += 1
            arr[i], arr[j] = arr[j], arr[i]
    arr[i + 1], arr[high] = arr[high], arr[i + 1]
    return i + 1


def randomized_quicksort(arr, low=0, high=None):
    """Sort arr[low..high] in place with a uniformly random pivot."""
    if high is None:
        high = len(arr) - 1
    while low < high:
        r = random.randint(low, high)              # uniform random pivot index
        arr[r], arr[high] = arr[high], arr[r]        # move the pivot to the end
        p = _partition_last(arr, low, high)
        if p - low < high - p:                       # recurse on the smaller side
            randomized_quicksort(arr, low, p - 1)
            low = p + 1                              # loop on the larger side
        else:
            randomized_quicksort(arr, p + 1, high)
            high = p - 1
    return arr


def deterministic_quicksort(arr, low=0, high=None):
    """Sort arr[low..high] in place using the first element as the pivot."""
    if high is None:
        high = len(arr) - 1
    while low < high:
        arr[low], arr[high] = arr[high], arr[low]    # first element becomes pivot
        p = _partition_last(arr, low, high)
        if p - low < high - p:
            deterministic_quicksort(arr, low, p - 1)
            low = p + 1
        else:
            deterministic_quicksort(arr, p + 1, high)
            high = p - 1
    return arr


if __name__ == "__main__":
    # Correctness on the edge cases the assignment calls out.
    cases = {
        "empty":            [],
        "single":           [42],
        "already sorted":   list(range(20)),
        "reverse sorted":   list(range(20, 0, -1)),
        "all identical":    [7] * 20,
        "many duplicates":  [random.randint(0, 4) for _ in range(30)],
        "random":           [random.randint(0, 1000) for _ in range(50)],
    }
    print("Edge-case correctness checks:")
    for name, data in cases.items():
        a = data.copy()
        b = data.copy()
        randomized_quicksort(a)
        deterministic_quicksort(b)
        ok = (a == sorted(data)) and (b == sorted(data))
        print(f"  {name:<16} {'PASS' if ok else 'FAIL'}")
