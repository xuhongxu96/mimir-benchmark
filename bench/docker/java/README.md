# The Java reduction image

`macrobenchmarks/java` is 23 real-world Java reduction benchmarks (the ISSTA 2025 "Static Program
Reduction via Type-Directed Slicing" suite): 13 that crash or mis-check a pinned Checker
Framework release under JDK 8, 2 that trip a specific `javac`, and 8 that provoke a NullAway
diagnostic through Error Prone under Gradle + JDK 21. Each oracle reaches its toolchain only
through an environment variable, and this image bakes every one of them under
`/opt/java-bench` with the matching variables set — so nothing is sourced and no `r.sh` is
rewritten.

The image is published as `cnsun/perses:java_v1`, and a `macrobenchmarks/java/*` benchmark selects
it on its own, so there is nothing here to build and no flag to remember —
`perses_benchmark.py` pulls it on first use:

```shell
cd ReductionBench
./perses_benchmark.py --benchmarks macrobenchmarks/java/checkerframework-3020 --reducers perses
```

Build it yourself only when changing what is in it:

```shell
./docker/java/build_image.sh            # ~10 min cold, ~2.3 GB
./docker/java/test_oracles.sh           # every oracle fires on its own program
docker push cnsun/perses:java_v1        # publish, once test_oracles.sh is clean
```

`build_image.sh --prefetch` downloads every payload to `staged/` on the host first, retrying
past GitHub's flaky release CDN, so the build reads them locally and cannot fail mid-download
(see "Downloads" below). Push a **new tag** rather than overwriting `java_v1` if the change
could alter a reduction's outcome: results are only comparable within one image. As
published, `java_v1` is

```
sha256:1853ac41723fcc82d91ffd283bbc12a5ff5258012d063727c7ee24fe25519831
```

Pin with `--image cnsun/perses@sha256:1853ac41...` to be certain which image produced a
result.

The image is *only* the Java environment. Everything else works exactly as it does for C:
`perses_benchmark.py` builds the reducer jars on the host, mounts the workspace and a Temurin
JDK 17 in, and runs `run_benchmark.py` inside. Which image that is comes from the benchmark's
directory (`IMAGE_BY_BENCHMARK_DIR` in `perses_benchmark.py`).

## How the oracles find their toolchains

Every `macrobenchmarks/java/*/r.sh` refers to its toolchain by an environment variable and bails
out with `Error: <VAR> is not set` if it is missing — it never hard-codes a path. The image
sets each variable to a baked location:

| Variable | Points at | Used by |
| --- | --- | --- |
| `JDK8_DIR` | `/opt/java-bench/jdk8` (Temurin 8u412) | every checkerframework-*, javac-8319461 |
| `JDK17_DIR` | `/opt/java-bench/jdk17` (Temurin 17.0.9) | javac-8288590 |
| `JDK21_DIR` | `/opt/java-bench/jdk21` (Temurin 21.0.2) | every nullaway-* |
| `GRADLE_DIR` | `/opt/java-bench/gradle` (Gradle 8.13) | every nullaway-* |
| `CHECKER_1_9_11 … CHECKER_3_42_0` | `/opt/java-bench/checkerframework-<version>` | the matching checkerframework-* |

Two names do not follow the obvious pattern and are set to match the **oracle**, not the
`required_env` metadata: `CHECKER_3_12` has no trailing `_0`, and `checkerframework-691`
actually reads `CHECKER_1_9_13` (its `required_env` line, which says `CHECKER3_12`, is stale).
`test_oracles.sh` is what enforces that the names are right: a mis-set variable surfaces as
the benchmark's own `Error: <VAR> is not set`, printed under the failure.

## The NullAway Gradle cache (offline reduction)

The nullaway-* builds pull the `net.ltgt.errorprone` 4.0.1 plugin, `error_prone_core` 2.29.0,
and one of six `com.uber.nullaway` versions from Maven Central. A reduction runs that build
tens of thousands of times, so `warm_gradle_cache.sh` downloads that whole dependency set at
build time and the image serves it **read-only** at reduction time via `GRADLE_RO_DEP_CACHE`.
A nullaway oracle therefore reproduces with the network unplugged:

```shell
docker run --rm --network none --user "$(id -u):$(id -g)" --env HOME=/tmp \
  -v "$PWD/macrobenchmarks/java/nullaway-97:/benchmark:ro" -w /tmp cnsun/perses:java_v1 \
  bash -c 'cp -a /benchmark /tmp/work && cd /tmp/work && ./r.sh'   # -> Found pattern.
```

Why a *read-only* cache rather than the plain baked `GRADLE_USER_HOME` the reducer's `$HOME`
would use: the reduction runs as an arbitrary host uid, and Gradle `chmod`s files inside its
user home on every invocation — which fails with `EPERM` on the root-owned baked tree, because
you can only `chmod` a file you own no matter what the mode bits say. So `GRADLE_USER_HOME` is
left unset (it defaults to the writable `$HOME/.gradle`, i.e. `/tmp/.gradle`), and only the
immutable dependency cache is shared, through `GRADLE_RO_DEP_CACHE`. `warm_gradle_cache.sh`
unsets that variable while warming, or the first version it resolves would turn the cache it
is writing into its own read-only cache and every later resolve would fail.

## What is in the image

| | |
| --- | --- |
| base | `ubuntu:22.04` |
| JDKs | Temurin 8u412, 17.0.9+9, 21.0.2+13, under `/opt/java-bench/jdk{8,17,21}` |
| Gradle | 8.13, under `/opt/java-bench/gradle` |
| Checker Framework | 1.9.11, 1.9.13, 2.1.10, 3.0.1, 3.6.0, 3.7.1, 3.12.0, 3.35.0, 3.36.0, 3.42.0 |
| Gradle dep cache | pre-warmed, read-only, under `/opt/java-bench/gradle-warm/caches` |
| `python3` | `run_benchmark.py` and `patch_oracle.py` run *inside* the container |
| `git` | no longer needed; drop it at the next image rebuild |
| `curl`, `unzip` | only used by `install_toolchains.sh` at build time |

## Downloads

`install_toolchains.sh` fetches each JDK, Gradle, and Checker release into `/opt/java-bench`,
one payload per `RUN` layer so a transient failure resumes from the last good layer. GitHub's
release CDN throws intermittent `504`s, so each installer first looks for a copy pre-staged in
`/staged` (populated by `build_image.sh --prefetch`, which retries on the host until each file
lands) and only downloads when one is absent. `staged/` is git-ignored; the versions live in
`install_toolchains.sh` and match the repo's own `install_*.sh`.

## Adding a benchmark

1. Drop the benchmark under `macrobenchmarks/java/<name>/` with its sources, an `info.properties`,
   and an `r.sh` that reaches its toolchain through an env var.
2. If it needs a Checker/JDK/Gradle version not baked here, add it to
   `install_toolchains.sh` (and the `ENV` block for a new `CHECKER_*`), and for a new nullaway
   dependency add its version to `warm_gradle_cache.sh`; then rebuild.
3. `./docker/java/test_oracles.sh <name>` — it must print `ok`.
