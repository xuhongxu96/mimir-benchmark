#!/usr/bin/env bash
#
# Install one pinned Go release into ${GO_ROOT}/<version>, with its own build cache.
#
#   install_toolchain.sh 1.17 <sha256 of the linux-amd64 archive>
set -o errexit
set -o nounset
set -o pipefail

readonly GO_ROOT="${GO_ROOT:-/opt/go}"

if [[ $# -ne 2 ]]; then
  echo "usage: $(basename "$0") <version> <sha256>" >&2
  exit 2
fi
readonly VERSION="$1"
readonly SHA256="$2"
readonly PREFIX="${GO_ROOT}/${VERSION}"

work_dir="$(mktemp -d)"
readonly WORK_DIR="${work_dir}"
trap 'rm -rf "${WORK_DIR}"' EXIT

curl --silent --show-error --fail --location --retry 5 --retry-delay 2 \
  --output "${WORK_DIR}/go.tar.gz" "https://dl.google.com/go/go${VERSION}.linux-amd64.tar.gz"
echo "${SHA256}  ${WORK_DIR}/go.tar.gz" | sha256sum --check --quiet
mkdir --parents "${PREFIX}"
tar --extract --gzip --file "${WORK_DIR}/go.tar.gz" --directory "${PREFIX}" --strip-components=1
rm -rf "${PREFIX}/doc" "${PREFIX}/test" "${PREFIX}/api"

# Later releases ship no compiled standard library. Compiling it here keeps that out of the
# first oracle query. The reducer runs as the calling user, who must be able to add to the cache.
GOROOT="${PREFIX}" GOCACHE="${PREFIX}/cache" GO111MODULE=off CGO_ENABLED=0 \
  "${PREFIX}/bin/go" build std
chmod --recursive a+rwX "${PREFIX}/cache"

GOROOT="${PREFIX}" "${PREFIX}/bin/go" version
