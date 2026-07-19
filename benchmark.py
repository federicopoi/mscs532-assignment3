"""
benchmark.py

Runs the empirical work for MSCS-532 Assignment 3 and writes the data and
figures used in the report:

  Quicksort:   Randomized vs Deterministic (first-element pivot) across four
               input distributions and several sizes.
               -> prints a table, writes quicksort_results.csv and quicksort_timing.png

  Hash table:  average search time as the table grows, with dynamic resizing on
               versus a fixed-size table, to show the effect of the load factor.
               -> prints a table, writes hashtable_results.csv and hashtable_loadfactor.png

Run:  python benchmark.py
"""

import time
import random
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from randomized_quicksort import randomized_quicksort, deterministic_quicksort
from hash_table_chaining import HashTableChaining

random.seed(42)


# ----------------------------------------------------------------------
# Part 1: Quicksort timing
# ----------------------------------------------------------------------
SIZES = [500, 1000, 2000, 5000, 10000]
TRIALS = 3


def make_data(kind, n):
    if kind == "random":
        return [random.randint(0, n) for _ in range(n)]
    if kind == "sorted":
        return list(range(n))
    if kind == "reverse":
        return list(range(n, 0, -1))
    if kind == "repeated":                       # many duplicates, small value range
        return [random.randint(0, max(1, n // 100)) for _ in range(n)]
    raise ValueError(kind)


def time_sort(sort_fn, data):
    """Best of TRIALS runs, each on a fresh copy of the data (seconds)."""
    best = None
    for _ in range(TRIALS):
        work = data.copy()
        start = time.perf_counter()
        sort_fn(work)
        elapsed = time.perf_counter() - start
        if best is None or elapsed < best:
            best = elapsed
    return best


def run_quicksort_benchmark():
    kinds = ["random", "sorted", "reverse", "repeated"]
    rows = []
    print(f"\n{'Distribution':<14}{'n':>8}{'Randomized (s)':>18}{'Deterministic (s)':>20}")
    print("-" * 60)
    for kind in kinds:
        for n in SIZES:
            data = make_data(kind, n)
            t_rand = time_sort(randomized_quicksort, data)
            t_det = time_sort(deterministic_quicksort, data)
            rows.append({"distribution": kind, "n": n,
                         "randomized_s": t_rand, "deterministic_s": t_det})
            print(f"{kind:<14}{n:>8}{t_rand:>18.6f}{t_det:>20.6f}")
        print("-" * 60)

    with open("quicksort_results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["distribution", "n", "randomized_s", "deterministic_s"])
        w.writeheader()
        w.writerows(rows)
    print("Wrote quicksort_results.csv")

    # one panel per distribution
    fig, axes = plt.subplots(1, 4, figsize=(18, 4.2))
    for ax, kind in zip(axes, kinds):
        xs = [r["n"] for r in rows if r["distribution"] == kind]
        yr = [r["randomized_s"] for r in rows if r["distribution"] == kind]
        yd = [r["deterministic_s"] for r in rows if r["distribution"] == kind]
        ax.plot(xs, yr, marker="o", label="Randomized")
        ax.plot(xs, yd, marker="s", label="Deterministic")
        ax.set_title(f"{kind.capitalize()} input")
        ax.set_xlabel("Input size (n)")
        ax.set_ylabel("Time (seconds)")
        ax.grid(True, alpha=0.3)
        ax.legend()
    fig.suptitle("Randomized vs Deterministic Quicksort by Input Distribution")
    fig.tight_layout()
    fig.savefig("quicksort_timing.png", dpi=120)
    print("Saved quicksort_timing.png")
    return rows


# ----------------------------------------------------------------------
# Part 2: Hash table load factor
# ----------------------------------------------------------------------
def avg_search_time(table, keys, samples=2000):
    """Average time for a successful search over a random sample of keys."""
    picks = [random.choice(keys) for _ in range(samples)]
    start = time.perf_counter()
    for k in picks:
        table.search(k)
    return (time.perf_counter() - start) / samples


def run_hashtable_benchmark():
    ns = [1000, 5000, 10000, 50000, 100000]
    rows = []
    print(f"\n{'n inserted':>12}{'resizing lf':>14}{'resize search (us)':>22}{'fixed lf':>12}{'fixed search (us)':>20}")
    print("-" * 82)
    for n in ns:
        keys = [f"key{i}" for i in range(n)]

        # (A) dynamic resizing on: load factor stays bounded
        dyn = HashTableChaining(initial_capacity=8, max_load=0.75)
        for i, k in enumerate(keys):
            dyn.insert(k, i)
        dyn_lf = dyn.load_factor()
        dyn_t = avg_search_time(dyn, keys) * 1e6           # microseconds

        # (B) fixed small table, no effective resizing: load factor grows with n
        fixed = HashTableChaining(initial_capacity=1024, max_load=float("inf"))
        for i, k in enumerate(keys):
            fixed.insert(k, i)
        fixed_lf = fixed.load_factor()
        fixed_t = avg_search_time(fixed, keys) * 1e6

        rows.append({"n": n, "resize_load_factor": dyn_lf, "resize_search_us": dyn_t,
                     "fixed_load_factor": fixed_lf, "fixed_search_us": fixed_t})
        print(f"{n:>12}{dyn_lf:>14.2f}{dyn_t:>22.4f}{fixed_lf:>12.1f}{fixed_t:>20.4f}")
    print("-" * 82)

    with open("hashtable_results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["n", "resize_load_factor", "resize_search_us",
                                          "fixed_load_factor", "fixed_search_us"])
        w.writeheader()
        w.writerows(rows)
    print("Wrote hashtable_results.csv")

    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    xs = [r["n"] for r in rows]
    ax.plot(xs, [r["resize_search_us"] for r in rows], marker="o", label="Dynamic resizing (load factor bounded)")
    ax.plot(xs, [r["fixed_search_us"] for r in rows], marker="s", label="Fixed size (load factor grows)")
    ax.set_title("Average Search Time vs Table Size")
    ax.set_xlabel("Number of keys inserted (n)")
    ax.set_ylabel("Average search time (microseconds)")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig("hashtable_loadfactor.png", dpi=120)
    print("Saved hashtable_loadfactor.png")
    return rows


if __name__ == "__main__":
    run_quicksort_benchmark()
    run_hashtable_benchmark()
    print("\nDone.")
