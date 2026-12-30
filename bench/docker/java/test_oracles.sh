#!/usr/bin/env bash
#
# Check that every macrobenchmarks/java oracle still fires inside the image.
#
#   ./test_oracles.sh                          # all benchmarks, image cnsun/perses:java_v1
#   ./test_oracles.sh -t my-tag nullaway-97    # one benchmark, another image
#
# One check per benchmark: the oracle exits 0 (prints "Found pattern.") on its own unreduced
# program. That is exactly what Perses verifies before it starts, and a benchmark whose oracle
# does not fire is unusable. An oracle whose toolchain env var is unset exits 1 with
# "Error: <VAR> is not set" rather than being mistaken for a program that merely does not
# reproduce the bug -- so a mis-set image surfaces as that message, printed below the failure.
#
# Unlike the C/Rust/SMT benchmarks these are multi-file, so the whole benchmark directory is
# copied into a throwaway workdir (the oracle globs `find . -name '*.java'` or runs Gradle
# over the tree, and writes output.txt next to the sources).
set -o nounset
set -o pipefail

readonly SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
readonly BENCHMARK_DIR="$(dirname "$(dirname "${SCRIPT_DIR}")")"
readonly JAVA_DIR="${BENCHMARK_DIR}/macrobenchmarks/java"

tag="cnsun/perses:java_v1"
benchmarks=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    -t | --tag)
      tag="$2"
      shift 2
      ;;
    -h | --help)
      sed -n '2,20p' "${BASH_SOURCE[0]}"
      exit 0
      ;;
    *)
      benchmarks+=("$1")
      shift
      ;;
  esac
done

if [[ ${#benchmarks[@]} -eq 0 ]]; then
  mapfile -t benchmarks < <(cd "${JAVA_DIR}" && ls -d */ | sed 's#/##' | sort)
fi

if ! docker image inspect "${tag}" > /dev/null 2>&1; then
  echo "ERROR: no such image: ${tag}. Build it with ${SCRIPT_DIR}/build_image.sh" >&2
  exit 1
fi

echo "Oracle check against ${tag} (${#benchmarks[@]} benchmarks)"
echo

failed=()

for benchmark in "${benchmarks[@]}"; do
  printf '  %-24s ' "${benchmark}"
  start=$(date +%s)
  # --user keeps anything the oracle writes owned by the caller, matching perses_benchmark.py;
  # HOME=/tmp mirrors the harness. The baked GRADLE_USER_HOME (world-writable) serves nullaway.
  output=$(docker run --rm \
    --user "$(id --user):$(id --group)" \
    --env HOME=/tmp \
    --volume "${JAVA_DIR}/${benchmark}:/benchmark:ro" \
    --workdir /tmp \
    "${tag}" \
    bash -c 'cp -a /benchmark /tmp/work && cd /tmp/work && ./r.sh' 2>&1)
  status=$?
  elapsed=$(($(date +%s) - start))

  if [[ "${status}" -eq 0 ]]; then
    printf 'ok            %4ds\n' "${elapsed}"
  else
    printf 'DOES NOT FIRE (exit %d) %4ds\n' "${status}" "${elapsed}"
    grep -m1 -E 'is not set|error:|Did not find pattern' <<< "${output}" | sed 's/^/      | /'
    failed+=("${benchmark}")
  fi
done

echo
if [[ ${#failed[@]} -gt 0 ]]; then
  echo "${#failed[@]} of ${#benchmarks[@]} benchmarks failed: ${failed[*]}" >&2
  exit 1
fi
echo "All ${#benchmarks[@]} oracles fire on their own program."
