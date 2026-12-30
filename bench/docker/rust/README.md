# The Rust reduction image

`macrobenchmarks/rust`'s nine rustc bugs each reproduce on one specific compiler, and the range
is wide: rustc 1.20.0 (August 2017) through nightly-2020-11-05. This image bakes in all
twelve toolchains they need, so a reduction never touches the network.

The image is published as `cnsun/perses:rust_v1`, and a `macrobenchmarks/rust/*` benchmark
selects it on its own, so there is nothing here to build and no flag to remember —
`perses_benchmark.py` pulls it on first use:

```shell
cd ReductionBench
./run_experiment.py --exp-name taotie_rust \
  --benchmarks-file benchmark_lists/taotie_2026_rust_benchmark_list.txt --reducers perses
```

Build it yourself only when changing what is in it — adding a toolchain for a new
benchmark, say:

```shell
./docker/rust/build_image.sh      # ~25 min cold, 5.5 GB
./docker/rust/test_oracles.sh     # every oracle fires, on the right compiler
docker push cnsun/perses:rust_v1  # publish, once test_oracles.sh is clean
```

Push a **new tag** rather than overwriting `rust_v1` if the change could alter a
reduction's outcome: results are only comparable within one image, and a moved tag makes
an old number impossible to reproduce or even to identify. As published, `rust_v1` is

```
sha256:fe098b026372404e5f8cfb25fbbacc3e9346c0929b4d00bc3a00011745b2790b
```

Quote that digest alongside any results worth keeping, and pin with
`--image cnsun/perses@sha256:fe098b02...` to be certain which image produced them.

The image is *only* the Rust environment. Everything else works exactly as it does for C:
`perses_benchmark.py` builds the jars on the host, mounts the workspace and a Temurin JDK
17 in, and runs `run_benchmark.py` inside. Which image that is comes from the benchmark's
directory (`IMAGE_BY_BENCHMARK_DIR` in `perses_benchmark.py`); `--image` overrides it, and
a run naming benchmarks from two directories that need different images is refused rather
than silently given one of them.

## Why rustup is gone

Every `r.sh` used to open with `rustup toolchain install <version>`, and reach its compiler
through `rustup run <version> rustc`. Both are now direct paths into `/opt/rust/<toolchain>`
(`RUSTC_ROOT` overrides the root). That removes three separate problems:

**A network fetch inside the reduction loop.** The oracle runs once per query — tens of
thousands of times over a reduction. `rustup toolchain install` is a no-op once the
toolchain is present, but it is a no-op that still has to decide so, and a reduction that
depends on `static.rust-lang.org` being reachable is a reduction that can fail hours in.

**A bare `rustc` means nothing reproducible.** Four oracles invoked plain `rustc`, which
under rustup resolves to whatever the machine's default toolchain happens to be. Three of
them — `rustc-77993`, `rustc-78336`, `rustc-78622` — record *different* nightlies in their
`compiler_version.txt`, so no single default was ever right for all three; whichever one was
installed, the other two were being reduced against a compiler they were not reported
against. Each is now pinned to the nightly in its own `compiler_version.txt`.
`rustc-70746` is the exception that proves the rule: its bare `rustc` was only a
`-Z parse-only` syntax gate, so any compiler that parses the program serves. It still has to
be *a* nightly — stable rejects `-Z`, which rules out its own 1.42.0 — so it names
nightly-2020-02-10, already in the image for `rustc-69039`.

**A missing toolchain that looked like a boring program.** A `rustc` that is not there fails
the same way a program that does not trigger the bug fails, and the reducer believes it: it
deletes the program and reports a spectacular reduction of nothing. Each oracle now checks
its compilers up front and exits **100**, which no reduction ever produces from a real
verdict, so the cause shows up in the log.

## Nightlies are named by publish date, not commit date

A nightly published on date D is built from the commit of **D-1**, so a benchmark's
`compiler_version.txt` and its toolchain name are always one day apart:

| benchmark | `compiler_version.txt` | toolchain |
| --- | --- | --- |
| `rustc-78336` | `31530e5d1 2020-10-20` | `nightly-2020-10-21` |
| `rustc-77993` | `1eaadebb3 2020-10-21` | `nightly-2020-10-22` |
| `rustc-78622` | `ffa2e7ae8 2020-10-24` | `nightly-2020-10-25` |

Reading the name off the commit date instead gives the *previous* nightly — and that
mistake does not announce itself, because all three of these ICEs still reproduce on the
neighbouring compiler. The oracle fires, the reduction succeeds, and the benchmark has
quietly stopped testing what it was reported against. This is why `test_oracles.sh` does
not stop at "the oracle fired": it reads `rustc --version` back out of the image and
compares it to `compiler_version.txt`. Resolve a new name against
`static.rust-lang.org/dist/<date>/channel-rust-nightly.toml`, which states the version that
date actually ships.

## What is in the image

| | |
| --- | --- |
| base | `ubuntu:22.04` |
| toolchains | 12, under `/opt/rust/<toolchain>`, named as rustup names them |
| `gcc`, `libc6-dev` | rustc shells out to `cc` to link; without them nothing builds |
| `valgrind` | `rustc-44800`'s oracle is a valgrind verdict |
| `python3` | `run_benchmark.py` and `patch_oracle.py` run *inside* the container |
| `git` | no longer needed; drop it at the next image rebuild |

No toolchain is on `PATH`. A bare `rustc` in the container is a "command not found", which
is the point: the ambiguity this image exists to remove should not be reachable by accident.

Each toolchain is installed from its pinned `rustc` and `rust-std` component tarballs on
`static.rust-lang.org` (see `install_toolchain.sh`), not the combined `rust-<version>`
tarball — that one also carries cargo, rust-docs and rls, and no oracle here invokes any of
them. `install_toolchain.sh` runs `rustc --version` at the end, so a toolchain that unpacked
but cannot run fails the build rather than a reduction.

Which benchmark pins which toolchain is on each `RUN` line of the `Dockerfile`, but that
comment is documentation; `test_oracles.sh` is what actually enforces the list.

## Adding a benchmark

1. Add a `RUN install_toolchain.sh <toolchain>` line for anything new, and rebuild. For a
   nightly, resolve the name from the dist manifest, not from the commit date — see above.
2. Point the new `r.sh` at `${RUSTC_ROOT}/<toolchain>/bin/rustc`, with the exit-100 guard.
3. `./test_oracles.sh <benchmark>` — it must print `ok`. If the benchmark has a
   `compiler_version.txt`, this is also what checks the pin is the exact compiler.
4. Add it to `benchmark_lists/taotie_2026_rust_benchmark_list.txt`.

Old nightlies do not expire: `static.rust-lang.org/dist/<date>/` still serves 2017 builds,
so a toolchain added today is still fetchable later.
