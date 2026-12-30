#!/usr/bin/env bash
#
# Build the macrobenchmarks/java reduction image.
#
#   ./build_image.sh                 # builds cnsun/perses:java_v1
#   ./build_image.sh -t my-tag       # builds my-tag
#   ./build_image.sh --prefetch      # download every payload to staged/ first, then build
#
# The build downloads three JDKs, Gradle, ten Checker Framework releases, and warms a Gradle
# dependency cache (~1 GB of downloads); budget ~10 minutes cold, for a ~2 GB image. Each
# stage is its own layer, so a rerun after a network hiccup resumes rather than restarting.
# --prefetch pulls the payloads on the host first (retrying past GitHub's flaky release CDN)
# so the build itself reads them from staged/ and cannot fail on a download.
set -o errexit
set -o nounset
set -o pipefail

readonly SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
readonly DEFAULT_TAG="cnsun/perses:java_v1"
readonly STAGED="${SCRIPT_DIR}/staged"

tag="${DEFAULT_TAG}"
prefetch=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    -t | --tag)
      tag="$2"
      shift 2
      ;;
    --prefetch)
      prefetch=1
      shift
      ;;
    -h | --help)
      sed -n '2,11p' "${BASH_SOURCE[0]}"
      exit 0
      ;;
    *)
      echo "unexpected argument: $1" >&2
      exit 2
      ;;
  esac
done

# Download <url> to staged/<name>, retrying until it succeeds. The docker build reads these
# instead of downloading, so GitHub's intermittent 504s cannot fail the build.
fetch() {
  local name=$1 url=$2
  local dest="${STAGED}/${name}"
  if [[ -s "${dest}" ]]; then
    echo "have ${name}"
    return
  fi
  echo ">>> prefetch ${name}"
  curl --fail --location --retry 20 --retry-delay 5 --retry-all-errors --connect-timeout 30 \
    --output "${dest}.part" "${url}"
  mv "${dest}.part" "${dest}"
}

if [[ "${prefetch}" -eq 1 ]]; then
  fetch jdk8.tar.gz "https://github.com/adoptium/temurin8-binaries/releases/download/jdk8u412-b08/OpenJDK8U-jdk_x64_linux_hotspot_8u412b08.tar.gz"
  fetch jdk17.tar.gz "https://github.com/adoptium/temurin17-binaries/releases/download/jdk-17.0.9%2B9/OpenJDK17U-jdk_x64_linux_hotspot_17.0.9_9.tar.gz"
  fetch jdk21.tar.gz "https://github.com/adoptium/temurin21-binaries/releases/download/jdk-21.0.2%2B13/OpenJDK21U-jdk_x64_linux_hotspot_21.0.2_13.tar.gz"
  fetch gradle-8.13-bin.zip "https://services.gradle.org/distributions/gradle-8.13-bin.zip"
  for v in 1.9.11 1.9.13 2.1.10 3.0.1 3.6.0 3.7.1 3.12.0 3.35.0 3.36.0 3.42.0; do
    fetch "checker-framework-${v}.zip" \
      "https://github.com/typetools/checker-framework/releases/download/checker-framework-${v}/checker-framework-${v}.zip"
  done
fi

docker build --tag "${tag}" "${SCRIPT_DIR}"

echo
echo "Built ${tag}. Verify every oracle fires with:"
echo "  ./docker/java/test_oracles.sh -t ${tag}"
echo "Then run a benchmark with:"
echo "  ./perses_benchmark.py --image ${tag} --benchmarks macrobenchmarks/java/checkerframework-3020 --reducers perses"
