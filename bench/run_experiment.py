#!/usr/bin/env python3
"""Run reducers over a list of benchmarks and summarize the results into CSV.

This is the one-command front end for the benchmark_v2 pipeline. It drives
`perses_benchmark.py` (which builds the jars, starts the docker image and runs
`run_benchmark.py` inside it), then aggregates the per-run JSON reports that
`run_benchmark.py` leaves behind into two CSV files:

  results.csv  one row per (benchmark, reducer, iteration) -- tidy, for analysis
  summary.csv  one row per (benchmark, reducer), averaged over iterations

The docker image follows from the benchmarks -- macrobenchmarks/rust/* runs in the Rust
image, everything else in the default one -- so --image is only for forcing a
different or custom build.

Every experiment is named: --exp-name picks the output directory and is recorded in every
report and row, so results from several experiments can be put side by side.

Examples:
  ./run_experiment.py --exp-name gcc_smoke \
      --benchmarks macrobenchmarks/c/gcc-71626 --reducers perses
  ./run_experiment.py --exp-name rust_smoke \
      --benchmarks macrobenchmarks/rust/rustc-78622 --reducers perses
  ./run_experiment.py --exp-name perses_vs_delta --benchmarks-file benchmark_lists/perses_2018_c_benchmark_list.txt \
      --reducers perses delta --iterations 3 --skip-build
  ./run_experiment.py --summarize-only benchmark_results/perses_vs_delta
"""
import argparse
import csv
import json
import re
import statistics
import subprocess
import sys
from pathlib import Path

from run_benchmark import is_report_name

SCRIPT_DIR = Path(__file__).resolve().parent
LAUNCHER = SCRIPT_DIR / "perses_benchmark.py"

# Columns of results.csv, in order. Keys are the fields of the JSON reports written
# by run_benchmark.py's report_generator().
ROW_FIELDS = [
    "experiment", "benchmark", "reducer", "environment", "jar_sha256", "iteration",
    "orig_tokens", "reduced_tokens", "reduction_pct",
    "queries", "time_s", "ret_code", "status", "result_dir",
]

SUMMARY_FIELDS = [
    "benchmark", "reducer", "runs", "ok_runs",
    "orig_tokens", "reduced_tokens_mean", "reduction_pct_mean",
    "queries_mean", "time_s_mean",
]


# It becomes a directory name.
EXPERIMENT_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")


def experiment_name(value: str) -> str:
    if not EXPERIMENT_NAME.fullmatch(value):
        raise argparse.ArgumentTypeError(
            f"{value!r} must start with a letter or digit and contain only letters, "
            "digits, '.', '_' and '-'")
    return value


def parse_args(argv=None):
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = p.add_mutually_exclusive_group()
    src.add_argument("-b", "--benchmarks", nargs="+", default=[],
                     help="Path-qualified benchmarks, e.g. macrobenchmarks/c/gcc-71626.")
    src.add_argument("--benchmarks-file", type=Path,
                     help="File with one path-qualified benchmark per line; "
                          "blank lines and #-comments are ignored.")
    p.add_argument("--exp-name", type=experiment_name, default=None,
                   help="Name of the experiment; required except with --summarize-only. "
                        "Recorded in every report and row, and names the output directory.")
    p.add_argument("-r", "--reducers", nargs="+", default=["perses"],
                   help="Reducers to run (default: perses).")
    p.add_argument("-i", "--iterations", type=int, default=1,
                   help="Repetitions per (benchmark, reducer) pair.")
    p.add_argument("-o", "--output-dir", type=Path, default=None,
                   help="Where the JSON reports and the CSVs go "
                        "(default: benchmark_results/<exp-name>).")
    p.add_argument("--summarize-only", type=Path, metavar="DIR",
                   help="Do not run anything; just aggregate the JSON reports in DIR.")
    # Forwarded verbatim to perses_benchmark.py.
    p.add_argument("--skip-build", action="store_true",
                   help="Reuse the jars already in ../bin instead of rebuilding.")
    p.add_argument("--jvm-flags", default=None)
    p.add_argument("--perses-flags", default=None)
    p.add_argument("--image", default=None,
                   help="Docker image to run. Defaults to the one the benchmarks need, "
                        "from the directory they live in (macrobenchmarks/rust/* needs the Rust "
                        "image); pass this only to force a different or custom one.")
    args = p.parse_args(argv)
    if not args.summarize_only and not args.exp_name:
        p.error("--exp-name is required")
    return args


def path_in_container(out_dir: Path) -> str:
    """out_dir relative to this tree, which is all the container sees of the host."""
    try:
        return str(out_dir.resolve().relative_to(SCRIPT_DIR))
    except ValueError:
        sys.exit(f"error: {out_dir} is outside {SCRIPT_DIR}, so the container cannot write to it")


def create_output_dir(out_dir: Path) -> None:
    # The CSVs average over everything in the directory, so a second experiment in it would
    # silently be mixed into the first.
    if out_dir.exists() and (not out_dir.is_dir() or any(out_dir.iterdir())):
        sys.exit(f"error: {out_dir} already exists and is not empty; "
                 "pick another --exp-name (or -o)")
    out_dir.mkdir(parents=True, exist_ok=True)


def read_benchmark_list(path: Path) -> list[str]:
    names = []
    for line in path.read_text().splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            names.append(line)
    if not names:
        sys.exit(f"error: no benchmarks listed in {path}")
    return names


def run_reductions(benchmarks, args, container_out_dir: str) -> None:
    cmd = [str(LAUNCHER)]
    if args.skip_build:
        cmd.append("--skip-build")
    for flag, value in (("--jvm-flags", args.jvm_flags),
                        ("--perses-flags", args.perses_flags),
                        ("--image", args.image)):
        if value:
            cmd += [flag, value]
    cmd += ["--benchmarks", *benchmarks,
            "--reducers", *args.reducers,
            "--iterations", str(args.iterations),
            "--exp-name", args.exp_name,
            "-o", container_out_dir]

    print(f"$ {' '.join(cmd)}\n", flush=True)
    # A reducer that dies must not abort the whole sweep: the JSON reports written
    # so far are still worth summarizing, so report and carry on to the CSV stage.
    rc = subprocess.run(cmd, cwd=SCRIPT_DIR).returncode
    if rc != 0:
        print(f"\nwarning: {LAUNCHER.name} exited {rc}; "
              f"summarizing whatever reports were produced.", file=sys.stderr)


def as_int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def load_rows(result_dir: Path) -> list[dict]:
    rows = []
    for path in sorted(result_dir.rglob("*.json")):
        if not is_report_name(path.name):
            continue
        try:
            report = json.loads(path.read_text())
        except json.JSONDecodeError:
            print(f"warning: skipping unparsable report {path}", file=sys.stderr)
            continue

        orig = as_int(report.get("Origin token count"))
        left = as_int(report.get("Token_remaining"))
        ret = as_int(report.get("Ret_code"))
        # run_benchmark.py substitutes the string "failed" when a reducer produces no
        # stat file, so a row is only trustworthy when the numbers actually parsed.
        ok = ret == 0 and left is not None
        pct = round(100.0 * (orig - left) / orig, 2) if ok and orig else None
        # Reports from before runs kept their results have no such directory.
        run_dir = path.with_suffix("")

        rows.append({
            "experiment": report.get("Experiment"),
            "benchmark": report.get("Benchmark"),
            "reducer": report.get("Reducer"),
            "environment": report.get("Environment"),
            "jar_sha256": report.get("Jar_sha256"),
            "iteration": as_int(report.get("Iteration")),
            "orig_tokens": orig,
            "reduced_tokens": left,
            "reduction_pct": pct,
            "queries": as_int(report.get("Query")),
            "time_s": as_int(report.get("Time")),
            "ret_code": ret,
            "status": "ok" if ok else "failed",
            "result_dir": str(run_dir.relative_to(result_dir)) if run_dir.is_dir() else None,
        })
    return rows


def mean(values):
    values = [v for v in values if v is not None]
    return round(statistics.mean(values), 2) if values else None


def summarize(rows: list[dict]) -> list[dict]:
    groups: dict[tuple, list[dict]] = {}
    for row in rows:
        groups.setdefault((row["benchmark"], row["reducer"]), []).append(row)

    summary = []
    for (benchmark, reducer), group in sorted(groups.items(), key=lambda kv: kv[0]):
        ok = [r for r in group if r["status"] == "ok"]
        summary.append({
            "benchmark": benchmark,
            "reducer": reducer,
            "runs": len(group),
            "ok_runs": len(ok),
            "orig_tokens": group[0]["orig_tokens"],
            "reduced_tokens_mean": mean([r["reduced_tokens"] for r in ok]),
            "reduction_pct_mean": mean([r["reduction_pct"] for r in ok]),
            "queries_mean": mean([r["queries"] for r in ok]),
            "time_s_mean": mean([r["time_s"] for r in ok]),
        })
    return summary


def write_csv(path: Path, fields: list[str], rows: list[dict]) -> None:
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {path}  ({len(rows)} rows)")


def print_table(summary: list[dict]) -> None:
    if not summary:
        return
    header = f"{'benchmark':<28} {'reducer':<10} {'tokens':>16} {'reduced%':>9} {'queries':>9} {'time(s)':>8}"
    print("\n" + header)
    print("-" * len(header))
    for s in summary:
        tokens = f"{s['orig_tokens']} -> {s['reduced_tokens_mean']}"
        failed = "" if s["ok_runs"] == s["runs"] else f"  ({s['runs'] - s['ok_runs']} FAILED)"
        print(f"{s['benchmark']:<28} {s['reducer']:<10} {tokens:>16} "
              f"{s['reduction_pct_mean']!s:>9} {s['queries_mean']!s:>9} "
              f"{s['time_s_mean']!s:>8}{failed}")


def main():
    args = parse_args()

    if args.summarize_only:
        out_dir = args.summarize_only
        if not out_dir.is_dir():
            sys.exit(f"error: {out_dir} is not a directory")
    else:
        benchmarks = (read_benchmark_list(args.benchmarks_file)
                      if args.benchmarks_file else args.benchmarks)
        if not benchmarks:
            sys.exit("error: pass --benchmarks or --benchmarks-file "
                     "(or --summarize-only to aggregate an existing run)")
        out_dir = args.output_dir or SCRIPT_DIR / "benchmark_results" / args.exp_name
        container_out_dir = path_in_container(out_dir)
        create_output_dir(out_dir)
        run_reductions(benchmarks, args, container_out_dir)

    rows = load_rows(out_dir)
    if not rows:
        sys.exit(f"error: no JSON reports found under {out_dir}")

    rows.sort(key=lambda r: (r["benchmark"] or "", r["reducer"] or "",
                             r["iteration"] if r["iteration"] is not None else -1))
    summary = summarize(rows)

    write_csv(out_dir / "results.csv", ROW_FIELDS, rows)
    write_csv(out_dir / "summary.csv", SUMMARY_FIELDS, summary)
    print_table(summary)

    failed = sum(1 for r in rows if r["status"] != "ok")
    if failed:
        print(f"\n{failed} of {len(rows)} runs FAILED", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
