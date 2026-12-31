#!/usr/bin/env bash
#
# Build the macrobenchmarks/go reduction image.
#
#   ./build_image.sh                 # builds cnsun/perses:go_v1
#   ./build_image.sh -t my-tag       # builds my-tag
#
# The build downloads the pinned Go releases from dl.google.com. Each is its own layer, so a
# rerun after a network failure resumes rather than starting over.
set -o errexit
set -o nounset
set -o pipefail

readonly SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
readonly DEFAULT_TAG="cnsun/perses:go_v1"

tag="${DEFAULT_TAG}"
while [[ $# -gt 0 ]]; do
  case "$1" in
    -t | --tag)
      tag="$2"
      shift 2
      ;;
    -h | --help)
      sed -n '2,9p' "${BASH_SOURCE[0]}"
      exit 0
      ;;
    *)
      echo "unexpected argument: $1" >&2
      exit 2
      ;;
  esac
done

docker build --tag "${tag}" "${SCRIPT_DIR}"

echo
echo "Built ${tag}. Run the benchmarks with:"
echo "  ./perses_benchmark.py --image ${tag} --benchmarks macrobenchmarks/go/go-49282 --reducers perses"
