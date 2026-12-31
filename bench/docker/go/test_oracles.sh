#!/usr/bin/env bash
#
# Check that every macrobenchmarks/go oracle accepts its unreduced program inside the image.
#
#   ./test_oracles.sh                      # all benchmarks, image cnsun/perses:go_v1
#   ./test_oracles.sh -t my-tag go-49282   # one benchmark, another image
#
# An oracle runs 20 times, because the compiler is parallel and a crash that shows up only
# sometimes would make a reduction depend on luck.
set -o nounset
set -o pipefail

readonly SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
readonly GO_DIR="${SCRIPT_DIR}/../../macrobenchmarks/go"

tag="cnsun/perses:go_v1"
if [[ "${1:-}" == "-t" ]]; then
  tag="$2"
  shift 2
fi
benchmarks=("$@")
if [[ ${#benchmarks[@]} -eq 0 ]]; then
  mapfile -t benchmarks < <(ls "${GO_DIR}")
fi

failed=0
for benchmark in "${benchmarks[@]}"; do
  accepted=$(docker run --rm --user "$(id --user):$(id --group)" --env HOME=/tmp \
    --volume "$(realpath "${GO_DIR}/${benchmark}"):/benchmark:ro" --workdir /tmp "${tag}" \
    bash -c 'cp /benchmark/prog.go /benchmark/r.sh . && n=0
             for _ in {1..20}; do ./r.sh > /dev/null 2>&1 && n=$((n + 1)); done; echo $n')
  echo "${benchmark}: ${accepted}/20"
  [[ "${accepted}" == 20 ]] || failed=1
done
exit "${failed}"
