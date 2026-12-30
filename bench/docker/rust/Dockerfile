# Reduction image for macrobenchmarks/rust.
#
# Every rustc a benchmark oracle needs is baked in at a pinned version. rustup is
# deliberately absent: the original r.sh scripts called `rustup toolchain install` on every
# oracle query, which put a network fetch inside the reduction loop, and left the meaning of
# a bare `rustc` up to whatever the global default happened to be. Here each toolchain is a
# self-contained tree under /opt/rust/<toolchain>, and each r.sh names the one it wants.
#
# Build with ./build_image.sh (which is just `docker build` with the right context).

FROM ubuntu:22.04

# gcc + libc6-dev: rustc shells out to `cc` to link, and cannot produce an executable
#   without them, so the wrong-code benchmarks fail at compile time if they are missing.
# valgrind: macrobenchmarks/rust/rustc-44800's oracle is a valgrind verdict.
# python3: run_benchmark.py and patch_oracle.py run *inside* this container.
# git: no longer needed; drop it at the next image rebuild.
RUN apt-get update \
  && apt-get install --yes --no-install-recommends \
    ca-certificates \
    curl \
    gcc \
    git \
    libc6-dev \
    python3 \
    valgrind \
  && rm -rf /var/lib/apt/lists/*

ENV RUSTC_ROOT=/opt/rust
COPY install_toolchain.sh /usr/local/bin/install_toolchain.sh

# One layer per toolchain: each is ~150 MB to download, and a single RUN loop would refetch
# all twelve whenever one of them failed. The comment on each line is the benchmark that
# pins it -- test_oracles.sh is what actually verifies this list is neither short nor stale.
#
# A nightly is named by its PUBLISH date, and a nightly published on date D is built from
# the commit of D-1. So a compiler_version.txt reading "(31530e5d1 2020-10-20)" is
# nightly-2020-10-*21*, not -20. Deriving the name from the commit date instead gives a
# neighbouring compiler that, for these three ICEs, still crashes -- so the mistake does not
# announce itself, and the benchmark quietly stops testing the compiler it was reported on.
RUN install_toolchain.sh 1.20.0              # rustc-44800 (buggy)
RUN install_toolchain.sh 1.33.0              # rustc-63791 (correct)
RUN install_toolchain.sh 1.34.0              # rustc-63791 (buggy)
RUN install_toolchain.sh 1.42.0              # rustc-70746 (buggy)
RUN install_toolchain.sh 1.47.0              # rustc-44800 (correct)
RUN install_toolchain.sh nightly-2019-10-30  # rustc-65934
RUN install_toolchain.sh nightly-2020-02-10  # rustc-69039 (buggy), rustc-70746 (parse gate)
RUN install_toolchain.sh nightly-2020-09-22  # rustc-77002
RUN install_toolchain.sh nightly-2020-10-21  # rustc-78336  (31530e5d1 2020-10-20)
RUN install_toolchain.sh nightly-2020-10-22  # rustc-77993  (1eaadebb3 2020-10-21)
RUN install_toolchain.sh nightly-2020-10-25  # rustc-78622  (ffa2e7ae8 2020-10-24)
RUN install_toolchain.sh nightly-2020-11-05  # rustc-69039 (correct)

# No toolchain is on PATH on purpose. A bare `rustc` is exactly the ambiguity this image
# exists to remove -- an oracle that wants a compiler has to say which one.
WORKDIR /tmp
