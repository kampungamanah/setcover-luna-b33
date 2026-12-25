[![make.fun](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918) [![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/kampungamanah/setcover-luna-b33/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918) [![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/kampungamanah/setcover-luna-b33/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

# Exact Set Cover (batch, Python stdlib)

Reads a batch of exact set-cover instances from stdin and prints, for
each case, the minimum number of subsets whose union is the whole
universe `{0..U-1}`, or `-1` when no cover exists. One answer per line.

## Input / output

```
T
U M
k i1 i2 ... ik      (M lines per case)
...
```

Constraints per the brief: `T` in 1..64, `U <= 40`, `M <= 64`.
Duplicate subsets, empty subsets, and impossible instances are handled.

Sample input:

```
2
5 4
3 0 1 2
2 2 3
2 3 4
3 0 2 4
4 3
2 0 1
2 1 2
1 0
```

Sample output:

```
2
-1
```

Run it with:

```sh
python3 main.py < input.txt
```

## Algorithm

Original bitmask branch-and-bound design (`main.py`, stdlib only):

- Elements are bits of a Python `int`; a subset is one mask, so cover
  operations are single integer ops.
- Pre-processing drops empty and duplicate subsets and every
  *dominated* subset (one that is a subset of another — swapping it
  for the larger set never hurts optimality). If the union of all
  subsets is not the universe, the answer is `-1` immediately.
- A greedy cover provides the initial upper bound; when it meets the
  root lower bound the case is solved without search.
- Lower bounds at every node: a `ceil(uncovered / largest set)` bound
  and a maximal *packing* bound — a greedily built set of uncovered
  elements no two of which any single subset can cover together, so
  each of them needs its own subset.
- Branching is DLX-style: pick the uncovered element covered by the
  fewest subsets and branch on including one of them (largest gain
  first). An element covered by exactly one subset is forced
  (essential-set reduction).
- Memoisation: an uncovered-mask already reached at a depth less than
  or equal to the current depth is never re-explored.

The search is exhaustive subject to those sound prunings, so every
answer is the exact optimum.

## Verification

- Fuzz vs. an independent brute-force solver (`tests/fuzz.py`):
  6,000 random small cases (U up to 12, M up to 16, including empty
  and duplicate subsets), **0 mismatches**.
- Benchmark on hard maximum-size instances (`tests/bench.py`):
  batches of T=64 cases with U=40, M=64 at several subset sizes plus
  planted-cover instances (384 hard cases in total). Measured on the
  build VM (shared CPU, so wall times are approximate; total process
  time ≈ 13.0 s, ≈ 34 ms per maximum-size case):

  | instance | T | time |
  | --- | --- | --- |
  | U=40 M=64, subset size 4 | 64 | ≈1.2 s |
  | U=40 M=64, subset size 6 | 64 | ≈2.9 s |
  | U=40 M=64, subset size 8 | 64 | ≈3.1 s |
  | U=40 M=64, subset size 10 | 64 | ≈4.4 s |
  | U=40 M=64, subset size 14 | 64 | ≈0.7 s |
  | U=40 M=64, planted 8×5 cover + noise | 64 | ≈5.2 s |

Reproduce with:

```sh
python3 tests/fuzz.py
python3 tests/bench.py
```

## License

MIT, see `LICENSE`.
