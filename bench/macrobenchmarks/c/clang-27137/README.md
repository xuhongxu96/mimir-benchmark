# clang-27137 — flaky benchmark

**This benchmark has a non-deterministic interestingness test and is not usable
with the current Perses.**

## What it is

`clang-27137` is a **wrong-code** bug: `r.sh` compiles `small.c` with a buggy
compiler (`clang-3.7.0 -O3 -m32`) and a reference compiler (`gcc-4.8.0 -m32 -O0`)
and reports the program interesting when their runtime outputs disagree. The
oracle depends on the *runtime behavior* of the miscompiled program, not on a
deterministic compiler crash/ICE.

## Why it is flaky

Because the interesting condition is a miscompiled program's output, the oracle
is non-deterministic across repeated runs of the *same* input. Observed exit
codes over six consecutive runs of the unmodified benchmark: `0, 0, 0, 1, 1, 0`.

The current Perses runs the initial sanity check multiple times and **refuses a
flaky oracle**, aborting with:

```
SanityCheckFailedException: property test is flaky (2 interesting / 4 uninteresting)
```

So a reduction of this benchmark cannot even start; it is not an orchestration
problem in `perses_benchmark.py` — it is a property of the benchmark.

## What to use instead

For reliable end-to-end runs, pick benchmarks with a **deterministic** oracle —
compiler crashes / ICEs (most `gcc-*` benchmarks). For example `gcc-60116` produces
a deterministic ICE (verified 4/4 runs interesting) and reduces cleanly.

Wrong-code benchmarks like this one would need a flakiness-tolerant oracle (e.g.
majority voting across N runs inside `r.sh`) before Perses will accept them.
