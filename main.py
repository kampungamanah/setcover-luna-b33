#!/usr/bin/env python3
"""Exact minimum set cover, batch stdin -> stdout.

Algorithm (original design): bitmask branch-and-bound.
  * Elements are bits of a Python int (U <= 40 fits easily).
  * Pre-processing: drop empty sets, drop duplicates, drop dominated
    sets (a set that is a subset of another can always be swapped for
    the larger one without hurting optimality).
  * A greedy cover gives the initial upper bound.
  * Lower bounds at every node:
      - ceil(uncovered / largest set) bound, and
      - a maximal "packing" bound: greedily collect uncovered elements
        no two of which can be covered by a single set; each such
        element needs its own set, so the packing size is a bound.
  * Branching (DLX-style): pick the uncovered element covered by the
    fewest sets and branch on including one of those sets.  An element
    covered by exactly one set is forced (essential-set reduction).
  * Memoisation: an uncovered-mask already reached at a depth <= the
    current depth is never re-explored.
The search is exhaustive subject to those sound prunings, so the
answer is the exact optimum, or -1 when the union of all sets does
not cover the universe.
"""
import sys

sys.setrecursionlimit(10000)


def solve_one(universe_size, masks):
    """Return size of a minimum cover of {0..universe_size-1}, or -1."""
    if universe_size == 0:
        return 0
    full = (1 << universe_size) - 1

    # --- pre-processing -------------------------------------------------
    uniq = {m & full for m in masks}
    uniq.discard(0)
    if not uniq:
        return -1
    union = 0
    for m in uniq:
        union |= m
    if union != full:
        return -1

    # Keep only maximal sets: sort by size descending, keep a set only
    # if it is not a subset of an already-kept (larger-or-equal) set.
    ordered = sorted(uniq, key=int.bit_count, reverse=True)
    sets = []
    for m in ordered:
        for kept in sets:
            if m & ~kept == 0:  # m subset of kept -> dominated
                break
        else:
            sets.append(m)

    # Sets covering each element; co-cover mask per element (union of
    # the sets containing it) for the packing bound.
    by_elem = [[] for _ in range(universe_size)]
    for m in sets:
        bits = m
        while bits:
            low = bits & -bits
            by_elem[low.bit_length() - 1].append(m)
            bits ^= low
    co = [0] * universe_size
    for e in range(universe_size):
        u = 0
        for m in by_elem[e]:
            u |= m
        co[e] = u
    # Branch candidates per element, largest first (static order; the
    # dynamic gain order is applied when branching).
    elem_order = sorted(range(universe_size), key=lambda e: len(by_elem[e]))
    # Packing-bound scan order: elements whose co-cover mask is smallest
    # first tends to produce a larger (stronger) packing.
    packing_order = sorted(range(universe_size),
                           key=lambda e: co[e].bit_count())
    max_set_size = max(m.bit_count() for m in sets)

    # --- greedy upper bound ---------------------------------------------
    def greedy():
        uncovered = full
        count = 0
        while uncovered:
            best_gain = 0
            best_mask = 0
            for m in sets:
                gain = (m & uncovered).bit_count()
                if gain > best_gain:
                    best_gain = gain
                    best_mask = m
            uncovered &= ~best_mask
            count += 1
        return count

    best = greedy()

    def packing_bound(uncovered):
        """Size of a maximal set of pairwise-incompatible elements."""
        rest = uncovered
        count = 0
        for e in packing_order:
            if rest >> e & 1:
                count += 1
                rest &= ~co[e]
                if not rest:
                    break
        return count

    # If greedy already meets the root lower bound, it is optimal.
    root_lb = max(packing_bound(full),
                  -(-universe_size // max_set_size))
    if root_lb >= best:
        return best

    memo = {}

    # --- branch and bound ------------------------------------------------
    def search(uncovered, depth, remaining):
        nonlocal best
        if not uncovered:
            if depth < best:
                best = depth
            return
        # Lower-bound pruning: size bound, then packing bound (inlined).
        lb = -(-remaining // max_set_size)
        if depth + lb >= best:
            return
        rest = uncovered
        packing = 0
        for e in packing_order:
            if rest >> e & 1:
                packing += 1
                rest &= ~co[e]
                if not rest:
                    break
        if packing > lb:
            lb = packing
            if depth + lb >= best:
                return
        # Memo pruning.
        seen = memo.get(uncovered)
        if seen is not None and seen <= depth:
            return
        memo[uncovered] = depth

        # Pick the uncovered element with fewest covering sets
        # (essential elements have exactly one and are forced).
        chosen = -1
        chosen_count = 1 << 30
        for e in elem_order:
            if uncovered >> e & 1:
                c = len(by_elem[e])
                if c < chosen_count:
                    chosen_count = c
                    chosen = e
                    if c == 1:
                        break

        candidates = by_elem[chosen]
        if len(candidates) == 1:
            m = candidates[0]
            search(uncovered & ~m, depth + 1,
                   remaining - (m & uncovered).bit_count())
            return
        scored = sorted(((m & uncovered).bit_count(), m)
                         for m in candidates)
        for gain, m in reversed(scored):
            search(uncovered & ~m, depth + 1, remaining - gain)
            # A cover using this element in `depth + lb` sets cannot be
            # beaten once best reaches that floor.
            if depth + lb >= best:
                return

    search(full, 0, universe_size)
    return best


def solve() -> None:
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    it = iter(data)
    t = int(next(it))
    out_lines = []
    for _ in range(t):
        try:
            u = int(next(it))
            m = int(next(it))
        except StopIteration:
            break
        masks = []
        for _ in range(m):
            k = int(next(it))
            mask = 0
            for _ in range(k):
                mask |= 1 << int(next(it))
            masks.append(mask)
        out_lines.append(str(solve_one(u, masks)))
    sys.stdout.write("\n".join(out_lines) + ("\n" if out_lines else ""))


if __name__ == "__main__":
    solve()
