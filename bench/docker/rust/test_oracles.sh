#!/usr/bin/env bash
#
# Check that every macrobenchmarks/rust oracle still fires inside the image.
#
#   ./test_oracles.sh                       # all benchmarks, image cnsun/perses:rust_v1
#   ./test_oracles.sh -t my-tag rustc-77993 # one benchmark, another image
#
# Two checks per benchmark:
#
#   1. The oracle exits 0 on its own unreduced mutant.rs. That is exactly what Perses
#      verifies before it starts, and a benchmark whose oracle does not fire is unusable.
#      An oracle naming a toolchain the image lacks exits 100 and is reported as MISSING
#      TOOLCHAIN, rather than as a rejection that later passes for a boring program.
#   2. The toolchain it pins really is the compiler in compiler_version.txt. Check 1 cannot
#      see this: these ICEs reproduce on neighbouring nightlies too, so a benchmark pinned
#      one day off still fires while no longer testing the compiler it was reported on.
#
# Each benchmark runs in a throwaway copy, because the oracles write their executables and
# output files next to the source.
set -o nounset
set -o pipefail

readonly SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
readonly BENCHMARK_DIR="$(dirname "$(dirname "${SCRIPT_DIR}")")"
readonly RUST_DIR="${BENCHMARK_DIR}/macrobenchmarks/rust"

tag="cnsun/perses:rust_v1"
benchmarks=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    -t | --tag)
      tag="$2"
      shift 2
      ;;
    -h | --help)
      sed -n '2,19p' "${BASH_SOURCE[0]}"
      exit 0
      ;;
    *)
      benchmarks+=("$1")
      shift
      ;;
  esac
done

if [[ ${#benchmarks[@]} -eq 0 ]]; then
  mapfile -t benchmarks < <(cd "${RUST_DIR}" && ls -d rustc-* | sort)
fi

if ! docker image inspect "${tag}" > /dev/null 2>&1; then
  echo "ERROR: no such image: ${tag}. Build it with ${SCRIPT_DIR}/build_image.sh" >&2
  exit 1
fi

echo "Oracle check against ${tag} (${#benchmarks[@]} benchmarks)"
echo

failed=()

# A firing oracle does NOT prove the right compiler is pinned: these ICEs survive across
# neighbouring nightlies, so an off-by-one in the toolchain name still passes. Where the
# benchmark records the compiler it was reported on, compare against it directly.
check_pinned_version() {
  local benchmark=$1
  local recorded_file="${RUST_DIR}/${benchmark}/compiler_version.txt"
  [[ -f "${recorded_file}" ]] || return 0

  # Compared verbatim against `rustc --version`, whose output is the first line of
  # compiler_version.txt: "rustc 1.49.0-nightly (1eaadebb3 2020-10-21)".
  local recorded
  recorded=$(grep -m1 '^rustc ' "${recorded_file}" | tr -d '\r' | sed 's/[[:space:]]*$//')
  [[ -n "${recorded}" ]] || return 0

  local toolchains
  mapfile -t toolchains < <(grep -oE '\$\{RUSTC_ROOT\}/[^/]+/bin/rustc' \
    "${RUST_DIR}/${benchmark}/r.sh" | cut -d/ -f2 | sort --unique)

  local installed
  installed=$(docker run --rm "${tag}" bash -c \
    "$(printf '/opt/rust/%s/bin/rustc --version; ' "${toolchains[@]}")" 2> /dev/null)

  if ! grep --quiet --fixed-strings --line-regexp "${recorded}" <<< "${installed}"; then
    printf '\n      | pins %s\n' "${toolchains[*]}"
    printf '      | which is %s\n' "$(paste -s -d ';' <<< "${installed}")"
    printf '      | but compiler_version.txt records %s\n' "${recorded}"
    return 1
  fi
}

for benchmark in "${benchmarks[@]}"; do
  printf '  %-14s ' "${benchmark}"
  start=$(date +%s)
  # --user keeps anything that escapes the container's copy owned by the caller, matching
  # how perses_benchmark.py runs the image.
  output=$(docker run --rm \
    --user "$(id --user):$(id --group)" \
    --env HOME=/tmp \
    --volume "${RUST_DIR}/${benchmark}:/benchmark:ro" \
    --workdir /tmp \
    "${tag}" \
    bash -c 'cp /benchmark/mutant.rs /benchmark/r.sh . && ./r.sh' 2>&1)
  status=$?
  elapsed=$(($(date +%s) - start))

  case "${status}" in
    0) if version_mismatch=$(check_pinned_version "${benchmark}"); then
      printf 'ok            %3ds\n' "${elapsed}"
    else
      printf 'WRONG COMPILER PINNED%s\n' "${version_mismatch}"
      failed+=("${benchmark}")
    fi ;;
    100)
      printf 'MISSING TOOLCHAIN  %s\n' "$(grep -m1 'no such rustc' <<< "${output}")"
      failed+=("${benchmark}")
      ;;
    *)
      printf 'FAILED (exit %d) %3ds\n' "${status}" "${elapsed}"
      sed 's/^/      | /' <<< "${output}" | tail -15
      failed+=("${benchmark}")
      ;;
  esac
done

echo
if [[ ${#failed[@]} -gt 0 ]]; then
  echo "${#failed[@]} of ${#benchmarks[@]} benchmarks failed: ${failed[*]}" >&2
  exit 1
fi
echo "All ${#benchmarks[@]} oracles fire, on the compiler each was reported against."
