#!/usr/bin/env bash

# Installs a pinned gopls into binaries/, for reducing Go programs with Mimir. Needs Go on PATH, as
# gopls itself does.

set -o errexit
set -o nounset
set -o pipefail

readonly VERSION="0.25.0"

SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &> /dev/null && pwd)
readonly DEST_DIR="${SCRIPT_DIR}/binaries/gopls-${VERSION}"
readonly BINARY="${DEST_DIR}/gopls"

if [[ -f "${BINARY}" ]]; then
  echo "gopls ${VERSION} is already installed at ${BINARY}"
  exit 0
fi

mkdir --parents "${DEST_DIR}"
# Without cgo the binary also runs in the reduction image, whose libc is older than most hosts'.
# The Go module proxy and checksum database verify the download.
CGO_ENABLED=0 GOBIN="${DEST_DIR}" go install "golang.org/x/tools/gopls@v${VERSION}"
echo "gopls ${VERSION} installed at ${BINARY}"
