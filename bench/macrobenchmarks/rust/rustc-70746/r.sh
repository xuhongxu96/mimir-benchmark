#!/usr/bin/env bash

# Longest per-process wall cap in this script is 30s (enforced by `timeout`);
# set the CPU limit to 2x=60s so real runs finish, but a process that outlives
# `timeout` (e.g. a compiler grandchild orphaned when its driver was SIGKILLed) is
# reaped by the kernel via RLIMIT_CPU, which `timeout` cannot reach across reparenting.
# The value below is in CPU seconds (ulimit -t sets RLIMIT_CPU).
ulimit -t 60
set -o nounset
set -o pipefail

# Toolchains baked into the reduction image; see docker/rust/Dockerfile. RUSTC_ROOT is
# overridable so the oracle also runs against a toolchain tree staged somewhere else.
#
# The gate below only has to parse the program, so any rustc that can will do -- but it
# does have to be a *nightly*, since stable rejects -Z, which rules out 1.42.0 itself.
# nightly-2020-02-10 is already in the image for rustc-69039, so naming it costs nothing.
readonly RUSTC_ROOT="${RUSTC_ROOT:-/opt/rust}"
readonly RUSTC_BUGGY="${RUSTC_ROOT}/1.42.0/bin/rustc"
readonly RUSTC_PARSER="${RUSTC_ROOT}/nightly-2020-02-10/bin/rustc"

# Exit 100, not 1: a missing compiler is not an uninteresting program.
for compiler in "${RUSTC_BUGGY}" "${RUSTC_PARSER}"; do
  if [[ ! -x "${compiler}" ]]; then
    echo "no such rustc: ${compiler}"
    exit 100
  fi
done

readonly OUTPUT="temp_compilation_output.tmp.txt"

if ! timeout -s 9 30 "${RUSTC_PARSER}" -Z parse-only mutant.rs &> /dev/null; then
  # make sure the source file is syntactically correct.
  exit 1
fi

if timeout -s 9 30 "${RUSTC_BUGGY}" mutant.rs &> "${OUTPUT}"; then
  exit 1
fi

if ! grep --quiet --fixed-strings "error: internal compiler error: src/librustc/traits/codegen/mod.rs" "${OUTPUT}"; then
  exit 1
fi

if ! grep --quiet --fixed-strings "[FulfillmentError(Obligation(predicate=Binder(TraitPredicate(<dyn Callback<T1, Output = ()> as std::ops::FnMut<(usize,)>>))" "${OUTPUT}"; then
  exit 1
fi

exit 0
