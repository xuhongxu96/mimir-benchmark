#!/usr/bin/env python3
"""Run large-program reduction experiments from the host with a single command.

Builds the reducer jars on the host (not inside the container), then runs the
reduction docker image non-interactively, mounting the benchmark tree and the jars in.
Any arguments other than this script's own flags are forwarded verbatim to
run_benchmark.py inside the container, e.g.:

    ./perses_benchmark.py --benchmarks macrobenchmarks/c/gcc-60116 --reducers perses --iterations 1
    ./perses_benchmark.py --skip-build --jvm-flags "-Xmx32G" --benchmarks macrobenchmarks/c/gcc-60116
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

DEFAULT_IMAGE = "cnsun/perses:perses_part_54_name_clang_trunk"
RUST_IMAGE = "cnsun/perses:rust_v1"
GO_IMAGE = "cnsun/perses:go_v1"
SMT_IMAGE = "cnsun/perses:smt_v1"
JAVA_IMAGE = "cnsun/perses:java_v1"
XML_IMAGE = "cnsun/perses:xml_v1"

# Benchmark directories that need an image other than the default. A benchmark is
# path-qualified (macrobenchmarks/rust/rustc-78622) and its directory fixes which toolchains its
# oracle calls, so the image follows from the benchmarks and does not have to be named.
# Everything absent from here runs in DEFAULT_IMAGE, which carries the C/C++
# toolchains; Rust, Go, SMT, the macrobenchmarks/java suite (its pinned Checker Framework/JDK/Gradle
# toolchains) and XML (the Saxon and BaseX jars its oracles read from XML_JAR_DIR) each need a
# separate one (see the READMEs under docker/).
IMAGE_BY_BENCHMARK_DIR = {
    "macrobenchmarks/rust": RUST_IMAGE,
    "macrobenchmarks/go": GO_IMAGE,
    "macrobenchmarks/smt": SMT_IMAGE,
    "macrobenchmarks/java": JAVA_IMAGE,
    "macrobenchmarks/xml": XML_IMAGE,
}

# The opam entrypoint only exports these; re-inject them so CompCert (ccomp) and
# the OCaml stublibs resolve once we bypass the entrypoint.
OPAM_ENV_KEYS = (
    "PATH",
    "CAML_LD_LIBRARY_PATH",
    "OCAML_TOPLEVEL_PATH",
    "OPAM_SWITCH_PREFIX",
    "MANPATH",
)

SCRIPT_DIR = Path(__file__).resolve().parent
# The reducer jars are Java 17 bytecode but the image ships only Java 11; run them
# on a portable Temurin JDK 17 that install_jdk17.sh downloads into binaries/jdk17.
JDK_DIR = SCRIPT_DIR / "binaries" / "jdk17"

# Where this tree is mounted inside the container, and the workdir the reduction runs in.
# Anything that has to name a path the container will see -- an output directory, a dump
# file -- builds it from here plus a path relative to the repo root.
CONTAINER_REPO_ROOT = "/tmp/perses/benchmark_v2"


# The Perses checkout install_perses.sh clones, whose reducer jars are what gets measured. A
# fixed path rather than a search: Perses lives here and nowhere else. (It was
# `bazelisk info workspace`, which answers "the workspace of the current directory" and so only
# worked while this tree was itself nested inside Perses.)
PERSES_DIR = SCRIPT_DIR / "perses"


def bazel_workspace(root: Path) -> Path:
    """Where Perses' MODULE.bazel is: the checkout root, or public/ under the B2 wrapper.

    Since that conversion the two are no longer the same directory. The mount root stays the
    checkout, which is what holds bin/ and what the container needs to see; only bazel itself
    has moved down a level.
    """
    for candidate in (root, root / "public"):
        if (candidate / "MODULE.bazel").exists():
            return candidate
    sys.exit(f"ERROR: no Perses checkout at {root}. Run ./install_perses.sh.")


def perses_workspace() -> Path:
    bazel_workspace(PERSES_DIR)
    return PERSES_DIR


def build(workspace: Path) -> None:
    # From inside the Perses workspace: the script resolves its own root with
    # `bazelisk info workspace`, which answers for the *current* directory, and ours is not a
    # bazel workspace at all.
    bazel = bazel_workspace(workspace)
    subprocess.run([str(bazel / "scripts" / "build-binaries.sh")], cwd=bazel, check=True)


def assert_binaries(bin_dir: Path) -> None:
    if not list(bin_dir.glob("*.jar")):
        sys.exit(f"ERROR: no reducer jars in {bin_dir}; run without --skip-build to build them.")


def ensure_image(image: str) -> None:
    if subprocess.run(["docker", "image", "inspect", image],
                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0:
        return
    # A locally built but unpushed image otherwise surfaces as "repository does not exist",
    # which reads as a typo rather than as "you have not published this yet".
    if subprocess.run(["docker", "pull", image]).returncode != 0:
        hint = {RUST_IMAGE: SCRIPT_DIR / "docker" / "rust" / "build_image.sh",
                GO_IMAGE: SCRIPT_DIR / "docker" / "go" / "build_image.sh",
                SMT_IMAGE: SCRIPT_DIR / "docker" / "smt" / "build_image.sh",
                JAVA_IMAGE: SCRIPT_DIR / "docker" / "java" / "build_image.sh",
                XML_IMAGE: SCRIPT_DIR / "docker" / "xml" / "build_image.sh"}.get(image)
        sys.exit(f"ERROR: {image} is neither present locally nor pullable."
                 + (f"\n       Build it with {hint}" if hint else ""))


def ensure_jdk() -> None:
    if not os.access(JDK_DIR / "bin" / "java", os.X_OK):
        subprocess.run([str(SCRIPT_DIR / "install_jdk17.sh")], check=True)


def values_for_flag(forwarded: list[str], *flags: str) -> list[str]:
    """The values of one nargs='+' flag in the args being forwarded to run_benchmark.py."""
    values: list[str] = []
    collecting = False
    for arg in forwarded:
        if arg in flags:
            collecting = True
        elif arg.startswith("-"):
            collecting = False
        elif collecting:
            values.append(arg)
    return values


def reducers_requested(forwarded: list[str]) -> list[str]:
    return values_for_flag(forwarded, "-r", "--reducers")


def benchmarks_requested(forwarded: list[str]) -> list[str]:
    return values_for_flag(forwarded, "-b", "--benchmarks")


def image_for_benchmarks(benchmarks: list[str]) -> str:
    """Which image these benchmarks need, taken from the directory each one lives in.

    Exits when they disagree rather than picking one: a benchmark run under the wrong
    image fails as a compiler that is simply absent, which reads like an uninteresting
    program rather than like a misconfigured run.
    """
    # The suite directory is everything above the subject, not the first path component:
    # the suites sit under macrobenchmarks/, so a leading component alone names that
    # container and would map every benchmark to the default image.
    wanted = {os.path.dirname(b): IMAGE_BY_BENCHMARK_DIR.get(os.path.dirname(b), DEFAULT_IMAGE)
              for b in benchmarks}
    if len(set(wanted.values())) > 1:
        listed = "\n".join(f"         {d} -> {i}" for d, i in sorted(wanted.items()))
        sys.exit("ERROR: these benchmarks do not all run in the same docker image:\n"
                 f"{listed}\n"
                 "       Run them in separate invocations, or force one with --image.")
    return next(iter(wanted.values()), DEFAULT_IMAGE)


def ensure_delta() -> None:
    """Build delta/multidelta/topformflat, on demand.

    Only the delta baseline needs them, and neither //src nor //test does, so they are
    built when a run actually asks for that reducer rather than as a prerequisite of
    every checkout. build_delta.sh is idempotent: it exits immediately once staged.

    It has to run on the host, not in the container: the image ships no flex, and
    topformflat is linked statically here precisely so the host-built binary still runs
    inside the older-glibc image.
    """
    subprocess.run([str(SCRIPT_DIR / "binaries" / "build_delta.sh")], check=True)


def capture_image_env(image: str) -> str:
    return subprocess.check_output(["docker", "run", "--rm", image, "env"], text=True)


def opam_env_args(image: str, capture=capture_image_env) -> list[str]:
    """Capture the opam-augmented environment from the image (which runs as the
    baked coq user via the entrypoint) so it can be re-injected for any host uid.

    `capture` is injected so this can be tested without a docker daemon.
    """
    out = capture(image)
    args: list[str] = []
    for line in out.splitlines():
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        if key not in OPAM_ENV_KEYS:
            continue
        # Prepend the JDK 17 bin so bare `java` resolves to it rather than the
        # image's Java 11, keeping the opam bin (ccomp) and /usr/bin compilers.
        if key == "PATH":
            value = f"/opt/jdk17/bin:{value}"
        args += ["--env", f"{key}={value}"]
    return args


def docker_command(image: str, bin_dir: Path, env_args: list[str],
                   jvm_flags: str, perses_flags: str, forwarded: list[str],
                   entry_script: str = "./run_benchmark.py") -> list[str]:
    """The docker invocation that runs `entry_script` inside the image.

    `entry_script` is a path in this tree, which the container sees at
    CONTAINER_REPO_ROOT. It is a parameter because the mounts, the uid mapping and the
    opam environment are the same whatever is being run in there -- evaluating recorded
    microbenchmarks needs all of that and none of run_benchmark.py.
    """
    return [
        "docker", "run", "--rm",
        # Some interestingness tests exit while a compiler they started (CompCert's ccomp, say)
        # is still running. When such a leftover compiler finishes, the first process in the
        # container has to clean up after it. Without --init that first process is our Python
        # script, which never does, so finished compilers pile up as dead entries in the process
        # list, hundreds per sweep, until the container stops. --init puts a small helper first
        # that cleans them up. It changes nothing about the reductions themselves.
        "--init",
        # --user makes every file the reduction writes host-owned regardless of
        # uid/gid (or root); --cap-add SYS_PTRACE enables LeakSanitizer.
        "--user", f"{os.getuid()}:{os.getgid()}",
        # Bypass the `opam exec --` entrypoint, which only works for uid 1000.
        "--entrypoint", "/bin/bash",
        "--cap-add", "SYS_PTRACE",
        # Docker's default seccomp profile allows personality() only for a few argument values,
        # and ADDR_NO_RANDOMIZE -- what the setarch below needs -- is not one of them. Without
        # this, setarch fails before it execs anything and the whole run is "Operation not
        # permitted". `unconfined` drops the syscall filter for the container; the narrower
        # option is a copy of the default profile with 0x0040000 added to personality's
        # allowed arguments, at the cost of a file to keep in step with upstream.
        "--security-opt", "seccomp=unconfined",
        *env_args,
        "--env", "HOME=/tmp",
        "--env", f"JVM_FLAGS={jvm_flags}",
        "--env", f"PERSES_FLAGS={perses_flags}",
        # The benchmark tree itself, at the path the container expects. It used to be the whole
        # Perses workspace, which happened to place this tree at that path while it was a
        # subdirectory of Perses. Mounting it directly also keeps the reducer's source out of the
        # container: all it needs from Perses is the jars below.
        "--volume", f"{SCRIPT_DIR}:{CONTAINER_REPO_ROOT}",
        "--volume", f"{bin_dir}:/tmp/binaries",
        "--volume", f"{JDK_DIR}:/opt/jdk17:ro",
        "--workdir", CONTAINER_REPO_ROOT,
        image,
        # ASLR is disabled for everything in the container. `setarch -R` sets the process
        # personality to ADDR_NO_RANDOMIZE and execs the entry script; the kernel then lays out
        # the stack, heap, libraries and mmap regions at the same addresses on every exec. The
        # personality survives fork and exec, so the entry script, the JVM, every r.sh and every
        # binary an r.sh compiles and runs all inherit it -- one wrapper here, nothing below it
        # has to know.
        #
        # Why: three C subjects, gcc-64990, gcc-65383 and gcc-66186, are crashes of a miscompiled
        # binary that reads memory it never initialized. Whether that read faults depends on the
        # garbage address it finds, and under ASLR that changes per run: 8 of the first two's 38
        # node_priority microbenchmarks crashed on 30-70% of runs, which a sweep sees as
        # sanity-check failures and a 5-run flakiness check can miss. Without ASLR every one
        # crashes every time. The one consequence to know about is that the -m64 binaries then
        # die of SIGBUS instead of SIGSEGV, which is why those oracles accept both (see their
        # info.properties).
        #
        # `$(uname -m)` is expanded by bash inside the container: setarch requires an
        # architecture argument even for the current one.
        "-c", f'setarch "$(uname -m)" -R {entry_script} "$@"', "_",
        *forwarded,
    ]


VALUE_FLAGS = ("--jvm-flags", "--perses-flags", "--image")


def glue_flag_values(argv: list[str]) -> list[str]:
    """Rewrite `--flag value` to `--flag=value` for the launcher's own value flags.

    argparse refuses a value that begins with '-' when it arrives as a separate
    argument, so the documented forms --jvm-flags "-Xmx32G" and
    --perses-flags "--query-caching false" would both die with "expected one argument".
    """
    glued: list[str] = []
    i = 0
    while i < len(argv):
        if argv[i] in VALUE_FLAGS and i + 1 < len(argv):
            glued.append(f"{argv[i]}={argv[i + 1]}")
            i += 2
        else:
            glued.append(argv[i])
            i += 1
    return glued


def parse_args(argv: list[str]) -> tuple[argparse.ArgumentParser, argparse.Namespace, list[str]]:
    parser = argparse.ArgumentParser(
        prog="perses_benchmark.py",
        description="Host-driven runner for perses reduction benchmarks.",
        epilog="Any other arguments (e.g. --benchmarks, --reducers, --iterations, -o) "
               "are forwarded to run_benchmark.py inside the container; -h lists them too.",
        # Only consume exact launcher flags; never abbreviation-match a forwarded arg.
        allow_abbrev=False,
        # Own -h so it can also render the forwarded run_benchmark.py flags.
        add_help=False,
    )
    parser.add_argument("-h", "--help", action="store_true",
                        help="Show this help, including the forwarded run_benchmark.py flags.")
    parser.add_argument("--skip-build", action="store_true", default=os.environ.get("SKIP_BUILD") == "1",
                        help="Reuse the jars already in bin/ instead of rebuilding on the host.")
    parser.add_argument("--jvm-flags", default=os.environ.get("JVM_FLAGS", ""),
                        help='JVM options for the reducers, e.g. --jvm-flags "-Xmx32G".')
    parser.add_argument("--perses-flags", default=os.environ.get("PERSES_FLAGS", ""),
                        help='Extra flags for Perses, e.g. --perses-flags "--query-caching false".')
    parser.add_argument("--image", default=None,
                        help="Docker image to run. Defaults to the one the benchmarks "
                             f"need, from the directory they live in: macrobenchmarks/rust -> "
                             f"{RUST_IMAGE}, macrobenchmarks/go -> {GO_IMAGE}, macrobenchmarks/smt -> {SMT_IMAGE}, macrobenchmarks/java -> "
                             f"{JAVA_IMAGE}, everything else -> {DEFAULT_IMAGE}. Pass this "
                             "only to force a different or custom image.")
    parser.add_argument("--dry-run", action="store_true",
                        help="Print the docker command and exit without building or running.")
    args, forwarded = parser.parse_known_args(glue_flag_values(argv))
    return parser, args, forwarded


def run_benchmark_locally(extra_args: list[str]) -> int:
    """Run run_benchmark.py on the host (no container). Only valid for queries that
    need neither the container nor the built jars, e.g. --help / --list-reducers."""
    return subprocess.run([sys.executable, str(SCRIPT_DIR / "run_benchmark.py"), *extra_args]).returncode


def print_help(parser: argparse.ArgumentParser) -> None:
    parser.print_help()
    print("\nForwarded to run_benchmark.py (--benchmarks, --reducers, --iterations, ...):\n")
    # Flush so our buffered output precedes the subprocess writing to the fd directly.
    sys.stdout.flush()
    run_benchmark_locally(["--help"])


def main() -> None:
    parser, args, forwarded = parse_args(sys.argv[1:])
    if args.help:
        print_help(parser)
        return

    # Info-only queries need neither the container nor the built jars; answer them
    # on the host so they are instant instead of triggering an image pull + build.
    if {"-lr", "--list-reducers"} & set(forwarded):
        sys.exit(run_benchmark_locally(forwarded))

    workspace = perses_workspace()
    bin_dir = workspace / "bin"
    image = args.image or image_for_benchmarks(benchmarks_requested(forwarded))

    if args.dry_run:
        try:
            env_args = opam_env_args(image)
        except (subprocess.CalledProcessError, FileNotFoundError):
            env_args = ["--env", "PATH=/opt/jdk17/bin:<opam-path>", "--env", "<opam-env>"]
        print(" ".join(docker_command(image, bin_dir, env_args,
                                      args.jvm_flags, args.perses_flags, forwarded)))
        return

    ensure_image(image)
    ensure_jdk()
    if "delta" in reducers_requested(forwarded):
        ensure_delta()
    if args.skip_build:
        assert_binaries(bin_dir)
    else:
        build(workspace)

    command = docker_command(image, bin_dir, opam_env_args(image),
                             args.jvm_flags, args.perses_flags, forwarded)
    sys.exit(subprocess.run(command).returncode)


if __name__ == "__main__":
    main()
