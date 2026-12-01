"""d-ary cuckoo hashing and elastic cuckoo hashing, reimplemented in Python.

Algorithm follows Skarlatos et al., ASPLOS 2020, Sections 2.3 and 4, and the
MIT-licensed reference C code (github.com/dskarlatos/ElasticCuckooHashing,
commit 1c9680c). Differences from the C code are listed in BASELINE_FIDELITY.md.
"""
import hashlib
import random


class Way:
    """One way of a cuckoo table: a slot array with its own keyed BLAKE2b hash."""

    def __init__(self, size, key):
        assert size & (size - 1) == 0, "size must be a power of two"
        self.size = size
        self.mask = size - 1
        self.key = key
        self.slots = [None] * size
        self.count = 0

    def index(self, x):
        h = hashlib.blake2b(x.to_bytes(8, "little"), digest_size=8, key=self.key).digest()
        return int.from_bytes(h, "little") & self.mask


class CuckooTable:
    def __init__(self, d, size, rng):
        self.d = d
        self.size = size
        self.ways = [Way(size, rng.getrandbits(64).to_bytes(8, "little")) for _ in range(d)]

    @property
    def capacity(self):
        return self.d * self.size

    @property
    def count(self):
        return sum(w.count for w in self.ways)


def _other_way(rng, d, way):
    w = rng.randrange(d - 1)
    return w if w < way else w + 1


def insert_regular(table, x, rng, max_attempts):
    """Random-walk insert. Returns (attempts, failed). On failure the homeless element is dropped, as in the C code."""
    way = rng.randrange(table.d)
    for attempt in range(1, max_attempts + 1):
        w = table.ways[way]
        i = w.index(x)
        old = w.slots[i]
        w.slots[i] = x
        if old is None:
            w.count += 1
            return attempt, False
        x = old
        way = _other_way(rng, table.d, way)
    return max_attempts, True


class ElasticTable:
    """Elastic cuckoo hash table with gradual resize (Section 4)."""

    def __init__(self, d, size, rng, rt, k, max_attempts, swaps=1, adaptive=False, max_steps=64):
        self.adaptive = adaptive
        self.max_steps = max_steps
        self.d = d
        self.rng = rng
        self.rt = rt
        self.k = k
        self.max_attempts = max_attempts
        self.swaps = swaps
        self.current = CuckooTable(d, size, rng)
        self.migrate = None
        self.pointers = None

    @property
    def resizing(self):
        return self.migrate is not None

    @property
    def count(self):
        return self.current.count + (self.migrate.count if self.migrate else 0)

    def _place(self, x, way):
        """Random walk across the old and new tables. Returns (attempts, failed)."""
        d, rng = self.d, self.rng
        for attempt in range(1, self.max_attempts + 1):
            w = self.current.ways[way]
            i = w.index(x)
            if self.migrate is not None and i < self.pointers[way]:
                w = self.migrate.ways[way]
                i = w.index(x)
            old = w.slots[i]
            w.slots[i] = x
            if old is None:
                w.count += 1
                return attempt, False
            x = old
            way = _other_way(rng, d, way)
        return self.max_attempts, True

    def live_occupancy(self):
        slots = sum(self.current.size - p for p in self.pointers)
        return self.current.count / slots if slots else 0.0

    def insert(self, x):
        return self._place(x, self.rng.randrange(self.d))

    def _rehash_one(self):
        """Advance one way's pointer by one slot; reinsert the element found there. Returns (attempts, failed)."""
        open_ways = [j for j in range(self.d) if self.pointers[j] < self.current.size]
        if not open_ways:
            return 0, False
        j = self.rng.choice(open_ways)
        w = self.current.ways[j]
        p = self.pointers[j]
        x = w.slots[p]
        self.pointers[j] = p + 1
        if x is None:
            return 0, False
        w.slots[p] = None
        w.count -= 1
        return self._place(x, self.rng.randrange(self.d))

    def step(self):
        """Run after each insert: start, advance or finish a resize. Returns (rehash_attempts, rehash_failures)."""
        if not self.resizing and self.current.count / self.current.capacity > self.rt:
            self.migrate = CuckooTable(self.d, self.current.size * self.k, self.rng)
            self.pointers = [0] * self.d
        attempts = failures = 0
        if self.resizing:
            for _ in range(self.swaps):
                a, f = self._rehash_one()
                attempts += a
                failures += f
            # Section 4 rule, absent from the C code: rehash more while the live region is fuller than rt.
            steps = 0
            while self.adaptive and steps < self.max_steps and self.live_occupancy() > self.rt:
                a, f = self._rehash_one()
                attempts += a
                failures += f
                steps += 1
            if all(p == self.current.size for p in self.pointers):
                self.current, self.migrate, self.pointers = self.migrate, None, None
        return attempts, failures


def fill_regular(d, size, seed, max_attempts, occ_max, bin_width):
    """Insert random 64-bit keys into a regular table up to occ_max (stored elements over capacity).

    Returns per-bin sums keyed by bin index: [inserts, attempts, failures].
    """
    rng = random.Random(seed)
    t = CuckooTable(d, size, rng)
    bins = {}
    target = int(occ_max * t.capacity)
    tried = 0
    while t.count < target and tried < 4 * target:
        occ = t.count / t.capacity
        a, f = insert_regular(t, rng.getrandbits(64), rng, max_attempts)
        tried += 1
        b = bins.setdefault(int(occ / bin_width), [0, 0, 0])
        b[0] += 1
        b[1] += a
        b[2] += f
    return bins


def fill_elastic(d, size, seed, rt, k, max_attempts, occ_max, bin_width, swaps=1, adaptive=False):
    """Insert random keys into an elastic table until occ_max inserts per original capacity.

    Occupancy on the x axis is inserts so far over the original capacity d*size, as in Figure 13.
    Returns per-bin sums: [inserts, insert_attempts, insert_failures, rehash_attempts, rehash_failures,
    resizing_inserts, resizing_failures]. An insert counts as resizing if a resize was active before or after it.
    """
    rng = random.Random(seed)
    t = ElasticTable(d, size, rng, rt, k, max_attempts, swaps, adaptive)
    cap0 = d * size
    bins = {}
    for n in range(int(occ_max * cap0)):
        occ = n / cap0
        was_resizing = t.resizing
        a, f = t.insert(rng.getrandbits(64))
        ra, rf = t.step()
        b = bins.setdefault(int(occ / bin_width), [0, 0, 0, 0, 0, 0, 0])
        resizing = was_resizing or t.resizing
        b[0] += 1
        b[1] += a
        b[2] += f
        b[3] += ra
        b[4] += rf
        b[5] += resizing
        b[6] += (f + rf) if resizing else 0
    return bins
