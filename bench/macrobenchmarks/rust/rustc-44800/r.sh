#!/usr/bin/env bash

# Longest per-process wall cap in this script is 60s (enforced by `timeout`);
# set the CPU limit to 2x=120s so real runs finish, but a process that outlives
# `timeout` (e.g. a compiler grandchild orphaned when its driver was SIGKILLed) is
# reaped by the kernel via RLIMIT_CPU, which `timeout` cannot reach across reparenting.
# The value below is in CPU seconds (ulimit -t sets RLIMIT_CPU).
ulimit -t 120

set -o nounset

readonly FILE="mutant.rs"

# Toolchains baked into the reduction image; see docker/rust/Dockerfile. RUSTC_ROOT is
# overridable so the oracle also runs against a toolchain tree staged somewhere else.
readonly RUSTC_ROOT="${RUSTC_ROOT:-/opt/rust}"
readonly RUSTC_BUGGY="${RUSTC_ROOT}/1.20.0/bin/rustc"
readonly RUSTC_CORRECT="${RUSTC_ROOT}/1.47.0/bin/rustc"
readonly RUSTC_CORRECT_2="${RUSTC_ROOT}/1.47.0/bin/rustc"

# Exit 100, not 1: a missing compiler is not an uninteresting program.
for compiler in "${RUSTC_BUGGY}" "${RUSTC_CORRECT}" "${RUSTC_CORRECT_2}"; do
  if [[ ! -x "${compiler}" ]]; then
    echo "no such rustc: ${compiler}"
    exit 100
  fi
done

if ! command -v valgrind > /dev/null; then
  echo "valgrind is not installed"
  exit 100
fi

readonly EXE_WRONG="./wrong.out"
if ! timeout -s 9 60 "${RUSTC_BUGGY}" -o "${EXE_WRONG}" "${FILE}"; then
  exit 1
fi

readonly EXE_CORRECT="./correct.out"
if ! timeout -s 9 60 "${RUSTC_CORRECT}" -o "${EXE_CORRECT}" "${FILE}"; then
  exit 1
fi

readonly EXE_CORRECT_2="./correct_2.out"
if ! timeout -s 9 60 "${RUSTC_CORRECT_2}" -o "${EXE_CORRECT_2}" "${FILE}"; then
  exit 1
fi

readonly OUTPUT_WRONG="wrong_output.txt"

if (timeout -s 9 30 valgrind "${EXE_WRONG}") &> "${OUTPUT_WRONG}"; then
  exit 1
fi

readonly OUTPUT_CORRECT_1="correct_output.txt"
readonly OUTPUT_CORRECT_2="correct_output_2.txt"
if ! timeout -s 9 30 valgrind "${EXE_CORRECT}"; then
  exit 1
fi

timeout -s 9 30 "${EXE_CORRECT}" &> "${OUTPUT_CORRECT_1}"

if ! timeout -s 9 30 valgrind "${EXE_CORRECT_2}"; then
  exit 1
fi
timeout -s 9 30 "${EXE_CORRECT_2}" &> "${OUTPUT_CORRECT_2}"

if ! diff "${OUTPUT_CORRECT_1}" "${OUTPUT_CORRECT_2}"; then
  exit 1
fi

exit 0
