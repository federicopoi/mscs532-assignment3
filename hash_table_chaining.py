"""
hash_table_chaining.py

MSCS-532 Assignment 3, Part 2.

A hash table that resolves collisions by chaining (each slot holds a list of
key-value pairs). It uses a universal hash function of the form

    h(k) = ((a * x + b) mod p) mod m

where p is a large prime, a and b are drawn at random, and x is an integer
derived from the key. Drawing (a, b) at random from a universal family keeps the
expected number of collisions low for any fixed set of keys (Cormen et al., 2022).

The table keeps its load factor (n / m) under a threshold by doubling the number
of slots when it grows too full and halving it when it becomes too sparse, so the
average chain stays short and insert/search/delete stay O(1) expected.
"""

import random


class HashTableChaining:
    def __init__(self, initial_capacity=8, max_load=0.75):
        self.m = initial_capacity                 # number of slots
        self.n = 0                                 # number of stored pairs
        self.max_load = max_load
        self.buckets = [[] for _ in range(self.m)]
        self.p = (1 << 61) - 1                     # large Mersenne prime (2^61 - 1)
        self._new_hash_params()

    def _new_hash_params(self):
        """Pick fresh random parameters for the universal hash function."""
        self.a = random.randrange(1, self.p)
        self.b = random.randrange(0, self.p)

    def _key_to_int(self, key):
        """Map any hashable key to an integer in [0, p)."""
        if isinstance(key, int):
            return key % self.p
        x = 0                                      # polynomial hash of str(key)
        for ch in str(key):
            x = (x * 131 + ord(ch)) % self.p
        return x

    def _hash(self, key):
        x = self._key_to_int(key)
        return ((self.a * x + self.b) % self.p) % self.m

    def _resize(self, new_m):
        """Rebuild the table with new_m slots and fresh hash parameters."""
        old = self.buckets
        self.m = new_m
        self.buckets = [[] for _ in range(self.m)]
        self._new_hash_params()
        self.n = 0
        for bucket in old:
            for k, v in bucket:
                self.insert(k, v)

    def insert(self, key, value):
        """Add or update a key-value pair."""
        i = self._hash(key)
        bucket = self.buckets[i]
        for idx, (k, _) in enumerate(bucket):
            if k == key:
                bucket[idx] = (key, value)         # update existing key
                return
        bucket.append((key, value))
        self.n += 1
        if self.n / self.m > self.max_load:        # too full: grow
            self._resize(self.m * 2)

    def search(self, key):
        """Return the value for key, or None if absent."""
        i = self._hash(key)
        for k, v in self.buckets[i]:
            if k == key:
                return v
        return None

    def delete(self, key):
        """Remove key. Return True if it was present."""
        i = self._hash(key)
        bucket = self.buckets[i]
        for idx, (k, _) in enumerate(bucket):
            if k == key:
                bucket.pop(idx)
                self.n -= 1
                if self.m > 8 and self.n / self.m < self.max_load / 4:
                    self._resize(self.m // 2)      # too sparse: shrink
                return True
        return False

    def load_factor(self):
        return self.n / self.m

    def __len__(self):
        return self.n


if __name__ == "__main__":
    ht = HashTableChaining()

    # insert 1000 pairs, updating a couple of keys along the way
    for i in range(1000):
        ht.insert(f"key{i}", i)
    ht.insert("key500", -1)                        # overwrite

    print("Self-test:")
    print(f"  size = {len(ht)}  slots = {ht.m}  load factor = {ht.load_factor():.2f}")
    print(f"  search key500 -> {ht.search('key500')}   (expected -1)")
    print(f"  search key999 -> {ht.search('key999')}   (expected 999)")
    print(f"  search missing -> {ht.search('nope')}   (expected None)")

    assert ht.delete("key500") is True
    assert ht.search("key500") is None
    assert ht.delete("key500") is False            # already gone
    print(f"  delete key500 then search -> {ht.search('key500')}   (expected None)")

    # confirm every remaining key is retrievable
    ok = all(ht.search(f"key{i}") == i for i in range(1000) if i != 500)
    print(f"  all remaining keys retrievable: {'PASS' if ok else 'FAIL'}")
