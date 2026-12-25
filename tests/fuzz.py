#!/usr/bin/env python3
"""Fuzz solve_one against an independent brute-force DP over masks."""
import itertools
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from main import solve_one  # noqa: E402


def brute(universe_size, masks):
    full = (1 << universe_size) - 1
    uniq = list({m & full for m in masks if m & full})
    for r in range(len(uniq) + 1):
        for combo in itertools.combinations(uniq, r):
            union = 0
            for m in combo:
                union |= m
            if union == full:
                return r
    return -1


def main():
    rng = random.Random(20261225)
    cases = 0
    mismatches = 0
    for trial in range(6000):
        u = rng.randint(0, 12)
        m = rng.randint(0, 16)
        masks = []
        for _ in range(m):
            # Vary density; sometimes duplicate / empty on purpose.
            p = rng.choice([0.1, 0.25, 0.4, 0.6])
            mask = 0
            for e in range(u):
                if rng.random() < p:
                    mask |= 1 << e
            masks.append(mask)
            if rng.random() < 0.1:
                masks.append(mask)
        got = solve_one(u, masks)
        want = brute(u, masks)
        cases += 1
        if got != want:
            mismatches += 1
            print(f"MISMATCH u={u} masks={masks} got={got} want={want}")
            if mismatches > 5:
                break
    print(f"fuzz cases={cases} mismatches={mismatches}")
    return 1 if mismatches else 0


if __name__ == "__main__":
    raise SystemExit(main())
