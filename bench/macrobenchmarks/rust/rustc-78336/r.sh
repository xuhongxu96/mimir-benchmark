#!/usr/bin/env bash

# Longest per-process wall cap in this script is 30s (enforced by `timeout`);
# set the CPU limit to 2x=60s so real runs finish, but a process that outlives
# `timeout` (e.g. a compiler grandchild orphaned when its driver was SIGKILLed) is
# reaped by the kernel via RLIMIT_CPU, which `timeout` cannot reach across reparenting.
# The value below is in CPU seconds (ulimit -t sets RLIMIT_CPU).
ulimit -t 60
set -o nounset
set -o pipefail

# Toolchain baked into the reduction image; see docker/rust/Dockerfile. RUSTC_ROOT is
# overridable so the oracle also runs against a toolchain tree staged somewhere else.
# Pinned to the nightly this bug was recorded against: compiler_version.txt says
# "1.49.0-nightly (31530e5d1 2020-10-20)", which ships in the nightly published the next
# day. See rustc-77993/r.sh for why a bare `rustc` cannot serve here.
readonly RUSTC_ROOT="${RUSTC_ROOT:-/opt/rust}"
readonly RUSTC="${RUSTC_ROOT}/nightly-2020-10-21/bin/rustc"

# Exit 100, not 1: a missing compiler is not an uninteresting program.
if [[ ! -x "${RUSTC}" ]]; then
  echo "no such rustc: ${RUSTC}"
  exit 100
fi

readonly OUTPUT="temp_compilation_output.tmp.txt"

if ! timeout -s 9 30 "${RUSTC}" -Z parse-only mutant.rs &> /dev/null; then
  # syntactically invalid.
  exit 1
fi
if timeout -s 9 30 "${RUSTC}" --crate-type=staticlib -C debuginfo=2 -C opt-level=z -C target-cpu=skylake mutant.rs &> "${OUTPUT}"; then
  exit 1
fi

if ! grep --quiet --fixed-strings "thread 'rustc' panicked at 'assertion failed: body.yield_ty.is_some() && universal_regions.yield_ty.is_some() ||" "${OUTPUT}"; then
  exit 1
fi

if ! grep --quiet --fixed-strings "error: internal compiler error: unexpected panic" "${OUTPUT}"; then
  exit 1
fi

if ! grep --quiet --fixed-strings "note: the compiler unexpectedly panicked. this is a bug." "${OUTPUT}"; then
  exit 1
fi
exit 0
