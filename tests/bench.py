#!/usr/bin/env python3
"""Benchmark hard instances at the brief's maximum size (U=40, M=64, T=64)."""
import os
import random
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from main import solve_one  # noqa: E402


def gen(rng, u, m, size):
    masks = []
    for _ in range(m):
        mask = 0
        for e in rng.sample(range(u), min(size, u)):
            mask |= 1 << e
        masks.append(mask)
    # Guarantee coverability: sprinkle singletons replaced by pairs is
    # unnecessary -- just ensure union is full by adding missing bits
    # to random sets.
    union = 0
    for mask in masks:
        union |= mask
    for e in range(u):
        if not (union >> e) & 1:
            i = rng.randrange(m)
            masks[i] |= 1 << e
    return masks


def run(label, cases):
    start = time.perf_counter()
    answers = [solve_one(40, masks) for masks in cases]
    elapsed = time.perf_counter() - start
    print(f"{label}: T={len(cases)} time={elapsed:.3f}s "
          f"answers min={min(answers)} max={max(answers)}")
    return elapsed


def main():
    rng = random.Random(987654321)
    total = 0.0
    for size in (4, 6, 8, 10, 14):
        cases = [gen(rng, 40, 64, size) for _ in range(64)]
        total += run(f"U=40 M=64 set-size={size}", cases)
    # Planted-cover instances: 8 disjoint blocks of 5 plus noise sets.
    cases = []
    for _ in range(64):
        masks = []
        perm = list(range(40))
        rng.shuffle(perm)
        for b in range(8):
            mask = 0
            for e in perm[b * 5:(b + 1) * 5]:
                mask |= 1 << e
            masks.append(mask)
        masks += gen(rng, 40, 56, 6)
        cases.append(masks)
    total += run("U=40 M=64 planted-8x5+noise", cases)
    print(f"total bench time={total:.3f}s")


if __name__ == "__main__":
    main()
