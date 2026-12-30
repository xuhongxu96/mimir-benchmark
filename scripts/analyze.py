#!/usr/bin/env python3
"""Compares reducer configurations pairwise and prints every statistic the paper quotes.

Reads either the published per-configuration CSVs (Subject,Query,Time,Token_remaining) or
ReductionBench's results.csv, in which several iterations of a subject are averaged first.

    analyze.py --baseline perses=perses_dfs_zeroed_0.csv --treatment fine=fine_dag_as_list_dfs_0.csv
"""

import argparse
import csv
import math
import statistics
import sys
from collections import defaultdict

METRICS = ("queries", "time_s", "tokens")

# Byte-identical source and oracle, so counting both would count one program twice.
DUPLICATES = {"gcc-66412": "gcc-60452"}


def load(path):
    """{subject: (queries, time_s, tokens)}; fails on a run that did not succeed."""
    runs = defaultdict(list)
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            if "Subject" in row:
                # The published CSVs end in summary rows that are not subjects.
                if "/" not in (row["Subject"] or ""):
                    continue
                subject = row["Subject"]
                values = (row["Query"], row["Time"], row["Token_remaining"])
            else:
                if row["status"] != "ok":
                    sys.exit(f"{path}: {row['benchmark']} has status {row['status']}")
                subject = row["benchmark"]
                values = (row["queries"], row["time_s"], row["reduced_tokens"])
            runs[subject.rsplit("/", 1)[-1]].append([float(v) for v in values])
    return {s: tuple(statistics.mean(c) for c in zip(*r)) for s, r in runs.items()}


def wilcoxon_p(differences):
    """Two-sided signed-rank test, normal approximation with tie correction; zeros dropped."""
    d = [x for x in differences if x]
    n = len(d)
    if n < 6:
        return float("nan")
    order = sorted(range(n), key=lambda i: abs(d[i]))
    ranks = [0.0] * n
    ties = 0
    i = 0
    while i < n:
        j = i
        while j + 1 < n and abs(d[order[j + 1]]) == abs(d[order[i]]):
            j += 1
        for k in range(i, j + 1):
            ranks[order[k]] = (i + j) / 2 + 1
        ties += (j - i + 1) ** 3 - (j - i + 1)
        i = j + 1
    w = sum(r for r, x in zip(ranks, d) if x > 0)
    mean = n * (n + 1) / 4
    variance = n * (n + 1) * (2 * n + 1) / 24 - ties / 48
    return math.erfc(abs(w - mean) / math.sqrt(2 * variance))


def compare(name, base, treat, excluded):
    subjects = sorted((set(base) & set(treat)) - set(excluded))
    unmatched = set(base) ^ set(treat)
    print(f"\n{name}: {len(subjects)} subjects")
    if unmatched:
        print(f"  WARNING, in only one configuration: {', '.join(sorted(unmatched))}")
    for m, metric in enumerate(METRICS):
        b = [base[s][m] for s in subjects]
        t = [treat[s][m] for s in subjects]
        ratios = [y / x for x, y in zip(b, t)]
        change = 100 * (sum(t) / sum(b) - 1)
        print(f"  {metric:8} mean {statistics.mean(b):9.1f} -> {statistics.mean(t):9.1f} ({change:+5.1f}%)"
              f"  geomean ratio {math.exp(statistics.mean(map(math.log, ratios))):.3f}"
              f"  better/same/worse {sum(r < 1 for r in ratios)}/{sum(r == 1 for r in ratios)}"
              f"/{sum(r > 1 for r in ratios)}"
              f"  p={wilcoxon_p([y - x for x, y in zip(b, t)]):.2g}")


def named_path(text):
    name, separator, path = text.partition("=")
    if not separator:
        raise argparse.ArgumentTypeError("expected NAME=PATH")
    return name, path


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--baseline", type=named_path, required=True)
    parser.add_argument("--treatment", type=named_path, action="append", required=True)
    parser.add_argument("--exclude", nargs="*", default=[], help="subjects to leave out, e.g. outliers")
    parser.add_argument("--keep-duplicates", action="store_true",
                        help=f"keep {', '.join(DUPLICATES)}, as the ICSE-NIER submission did")
    args = parser.parse_args()
    excluded = list(args.exclude) + ([] if args.keep_duplicates else list(DUPLICATES))
    base_name, base_path = args.baseline
    base = load(base_path)
    for name, path in args.treatment:
        compare(f"{name} vs {base_name}", base, load(path), excluded)


if __name__ == "__main__":
    main()
