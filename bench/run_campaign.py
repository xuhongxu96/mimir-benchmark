#!/usr/bin/env python3
"""Runs the FSE 2027 demo experiments.

Each (config, subject, repeat) is one run_experiment.py run with its own output directory, so an
interrupted campaign resumes where it stopped: finished runs are skipped, unfinished ones restart.
Create a file named STOP in the output directory to stop after the runs in progress.
"""
import argparse
import csv
import hashlib
import json
import random
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

from instrument_subject import instrument
from project_subject import make_project_subject

BINARIES = "/tmp/perses/benchmark_v2/binaries"
COMMON = "--query-caching false --enable-latra false --enable-trec false"
PERSES = f"{COMMON} --default-list-minimizer-for-kleene DFS"
HDD = f"{COMMON} --default-list-minimizer-for-hdd DFS"
SERVER = {
    "c": f"--mimir-c-language-server-cmd {BINARIES}/clangd-18/bin/clangd",
    "java": f"--mimir-java-language-server-cmd {BINARIES}/start_jdtls.sh",
    "rust": f"--mimir-rust-language-server-cmd {BINARIES}/rust-analyzer-2026-12-21/rust-analyzer",
    "go": f"--mimir-go-language-server-cmd {BINARIES}/gopls-0.25.0/gopls",
}


def mimir(algorithm: str, zeroed: str) -> str:
    return (f"{PERSES} --alg mimir --mimir-reduction-algorithm {algorithm} "
            f"--mimir-further-reduce-nodes-with-zeroed-out-degree {zeroed}")


CONFIGS = {
    "perses": f"{PERSES}",
    "mimir_fine": mimir("FINE_DAG_AS_LIST", "false"),
    "mimir_dag": mimir("DAG_AS_LIST", "false"),
    "mimir_fine_zeroed": mimir("FINE_DAG_AS_LIST", "true"),
    "hdd": f"{HDD} --alg hdd",
    "hdd_mimir_fine": f"{HDD} --alg hdd-mimir --mimir-reduction-algorithm FINE_DAG_AS_LIST",
    "creduce": None,
}
# gcc-66412 is left out: its source and oracle are the same as those of gcc-60452.
C_SUBJECTS = """clang-18596 clang-19595 clang-20680 clang-21467 clang-21582 clang-22337 clang-22382
clang-22704 clang-23309 clang-23353 clang-25900 clang-26350 clang-26760 clang-27137 clang-27747
clang-31259 gcc-58731 gcc-59903 gcc-60116 gcc-60452 gcc-61047 gcc-61383 gcc-61917 gcc-64990
gcc-65383 gcc-66186 gcc-66375 gcc-66691 gcc-70127 gcc-70586 gcc-71626""".split()
JAVA_SUBJECTS = [f"checkerframework-{n}" for n in (577, 689, 691, 4614)]
# Multi-file projects of which only the primary file is reduced. nullaway-791a is left out: its bug
# survives emptying that file.
JAVA_PROJECTS = ([f"checkerframework-{n}" for n in (1291, 3020, 3021, 3022, 3619, 3850, 6030, 6077, 6388)]
                 + ["javac-8288590", "javac-8319461"]
                 + [f"nullaway-{n}" for n in ("102", "103", "176", "323", "347", "791b", "97")])
RUST_SUBJECTS = [f"rustc-{n}" for n in
                 (44800, 63791, 65934, 69039, 70746, 77002, 77993, 78336, 78622)]
GO_SUBJECTS = sorted(d.name for d in (Path(__file__).resolve().parent / "macrobenchmarks/go").iterdir())
CREDUCE_IMAGE = "cnsun/perses:c_creduce_v1"
MECHANISM_IMAGE = {"c": "cnsun/perses:perses_part_54_name_clang_trunk",
                   "java": "cnsun/perses:java_v1"}
BENCH_IN_CONTAINER = "/tmp/perses/benchmark_v2"
# The largest programs fill about 20 GB while being parsed; with 8 GB, gcc-70127 runs out of memory.
JVM_FLAGS = "-Xmx24g"


def plan(repeats: int) -> list[tuple[str, str, str, int]]:
    """Orders whole repeats one after another, so that stopping early leaves complete repeats."""
    jobs = []
    for repeat in range(1, repeats + 1):
        batch = [(c, "c", s, repeat) for s in C_SUBJECTS
                 for c in ("perses", "mimir_fine", "mimir_dag", "hdd", "hdd_mimir_fine")]
        batch += [(c, lang, s, repeat)
                  for lang, subjects in (("java", JAVA_SUBJECTS), ("rust", RUST_SUBJECTS))
                  for s in subjects for c in ("perses", "mimir_fine")]
        # Shuffled so that load on the machine does not favour one configuration.
        random.Random(repeat).shuffle(batch)
        jobs += batch
    zeroed = [("mimir_fine_zeroed", lang, s, 1)
              for lang, subjects in (("c", C_SUBJECTS), ("java", JAVA_SUBJECTS),
                                     ("rust", RUST_SUBJECTS)) for s in subjects]
    creduce = [("creduce", "c", s, r) for r in range(1, repeats + 1) for s in C_SUBJECTS]
    return jobs + zeroed + creduce


def java_projects_plan(repeats: int) -> list[tuple[str, str, str, int]]:
    jobs = []
    for repeat in range(1, repeats + 1):
        batch = [(c, "java", s, repeat) for s in JAVA_PROJECTS for c in ("perses", "mimir_fine")]
        random.Random(repeat).shuffle(batch)
        jobs += batch
    return jobs


def go_plan(repeats: int) -> list[tuple[str, str, str, int]]:
    jobs = []
    for repeat in range(1, repeats + 1):
        batch = [(c, "go", s, repeat) for s in GO_SUBJECTS for c in ("perses", "mimir_fine")]
        random.Random(repeat).shuffle(batch)
        jobs += batch
    return jobs


def mechanism_plan(lang: str) -> list[tuple[str, str, str, int]]:
    """The instrumented runs, with the comparison the paper needs most first."""
    if lang == "java":
        return [(c, "java", s, 1) for s in JAVA_SUBJECTS for c in ("perses", "mimir_fine")]
    return [(c, "c", s, 1)
            for group in (("perses", "mimir_fine"), ("mimir_dag",), ("hdd", "hdd_mimir_fine"))
            for s in C_SUBJECTS for c in group]


def estimate_memory_in_gb(config: str, source_size_in_kb: float) -> float:
    """Upper estimate, fitted to the peak resident sizes of ten C subjects.

    Memory peaks while the original program is parsed and is not returned afterwards.
    """
    if config == "creduce":
        return 2
    return min(26, 3 + 0.1 * source_size_in_kb, 13 + 0.018 * source_size_in_kb)


def read_status(directory: Path) -> str | None:
    results = directory / "results.csv"
    if not results.is_file():
        return None
    rows = list(csv.DictReader(results.open()))
    return rows[0]["status"] if len(rows) == 1 else None


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--memory-in-gb", type=float, default=108)
    parser.add_argument("--only-subjects", nargs="+", help="Run only these subjects.")
    parser.add_argument("--only-configs", nargs="+", choices=CONFIGS)
    parser.add_argument("--mechanism", choices=("c", "java"),
                        help="Log per query whether the candidate compiles; times are not usable.")
    parser.add_argument("--java-projects", action="store_true",
                        help="Run the multi-file Java subjects instead of the main campaign.")
    parser.add_argument("--go", action="store_true",
                        help="Run the Go subjects instead of the main campaign.")
    args = parser.parse_args()
    bench, output = Path(__file__).resolve().parent, args.output.resolve()
    if bench not in output.parents:
        sys.exit(f"{output} is not visible in the container; use a directory in {bench}.")
    output.mkdir(parents=True, exist_ok=True)
    jar = bench / "perses/bin/perses_deploy.jar"

    def jar_digest() -> str:
        return hashlib.sha256(jar.read_bytes()).hexdigest()

    digest = jar_digest()
    manifest = output / "manifest.json"
    content = {"jar_sha256": digest, "jobs": args.jobs, "configs": CONFIGS, "servers": SERVER,
               "jvm_flags": JVM_FLAGS, "memory_in_gb": args.memory_in_gb}
    if manifest.exists():
        if json.loads(manifest.read_text()) != content:
            sys.exit(f"{manifest} describes a different setup; use a new output directory.")
    else:
        manifest.write_text(json.dumps(content, indent=2) + "\n")

    def memory_of(job: tuple[str, str, str, int]) -> float:
        directory = bench / "macrobenchmarks" / job[1] / job[2]
        size = max(f.stat().st_size for f in directory.rglob("*")
                   if f.suffix in (".c", ".java", ".rs", ".go"))
        return estimate_memory_in_gb(job[0], size / 1024)

    if args.mechanism:
        jobs = mechanism_plan(args.mechanism)
    elif args.java_projects:
        jobs = java_projects_plan(args.repeats)
    elif args.go:
        jobs = go_plan(args.repeats)
    else:
        jobs = plan(args.repeats)
    pending = [job for job in jobs
               if (args.only_subjects is None or job[2] in args.only_subjects)
               and (args.only_configs is None or job[0] in args.only_configs)
               and read_status(output / f"{job[0]}-r{job[3]}-{job[2]}") != "ok"]
    memory_in_use = 0.0
    memory_changed = threading.Condition()
    log_lock = threading.Lock()

    def log(message: str) -> None:
        with log_lock, (output / "campaign.log").open("a") as f:
            f.write(f"{time.strftime('%F %T')} {message}\n")

    def worker() -> None:
        nonlocal memory_in_use
        while True:
            with memory_changed:
                # Strictly in order: letting small jobs overtake would starve the large ones.
                memory_changed.wait_for(
                    lambda: not pending or memory_in_use + memory_of(pending[0])
                    <= args.memory_in_gb)
                if not pending or (output / "STOP").exists():
                    return
                job = pending.pop(0)
                memory_in_use += memory_of(job)
            try:
                run(job)
            finally:
                with memory_changed:
                    memory_in_use -= memory_of(job)
                    memory_changed.notify_all()

    def run(job: tuple[str, str, str, int]) -> None:
        config, lang, subject, repeat = job
        name = f"{config}-r{repeat}-{subject}"
        directory = output / name
        if jar_digest() != digest:
            (output / "STOP").touch()
            log("STOPPING: the reducer jar changed")
            return
        if directory.exists():
            shutil.rmtree(directory)
        benchmark = f"macrobenchmarks/{lang}/{subject}"
        if args.mechanism:
            copy, queries = output / "subjects" / config / subject, output / "queries" / f"{name}.txt"
            queries.parent.mkdir(exist_ok=True)
            queries.unlink(missing_ok=True)
            instrument(bench / benchmark, copy,
                       f"{BENCH_IN_CONTAINER}/{queries.relative_to(bench)}")
            benchmark = str(copy.relative_to(bench))
        if args.java_projects:
            copy = output / "subjects" / name
            make_project_subject(bench / benchmark, copy, f"{BENCH_IN_CONTAINER}/{benchmark}")
            benchmark = str(copy.relative_to(bench))
        command = [str(bench / "run_experiment.py"), "--exp-name", name, "--skip-build",
                   "--output-dir", str(directory),
                   "--benchmarks", benchmark]
        if args.mechanism or args.java_projects:
            command += ["--image", MECHANISM_IMAGE[args.mechanism or "java"]]
        if config == "creduce":
            command += ["--reducers", "creduce", "--image", CREDUCE_IMAGE]
        else:
            flags = CONFIGS[config]
            if "mimir" in config:
                flags += " " + SERVER[lang]
            command += ["--reducers", "perses", f"--jvm-flags={JVM_FLAGS}",
                        f"--perses-flags={flags}"]
        log(f"start {name}")
        with (output / f"{name}.log").open("w") as f:
            code = subprocess.run(command, cwd=bench, stdout=f, stderr=f,
                                  stdin=subprocess.DEVNULL).returncode
        log(f"done {name} exit={code} status={read_status(directory)}")

    threads = [threading.Thread(target=worker) for _ in range(args.jobs)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    log("campaign finished")


if __name__ == "__main__":
    main()
