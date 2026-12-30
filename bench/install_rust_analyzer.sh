#!/usr/bin/env bash

# Installs a pinned rust-analyzer into binaries/, for reducing Rust programs with Mimir.

set -o errexit
set -o nounset
set -o pipefail

readonly RELEASE="2026-12-21"
readonly BINARY_SHA256="f6fdb31fc36e77973b4e4a071202d84bd25a47caefd83dc7ebca3695da06221b"
# The gnu build, not the musl one: the latter needs a musl loader that the images lack.
readonly URL="https://github.com/rust-lang/rust-analyzer/releases/download/${RELEASE}/rust-analyzer-x86_64-unknown-linux-gnu.gz"

SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &> /dev/null && pwd)
readonly DEST_DIR="${SCRIPT_DIR}/binaries/rust-analyzer-${RELEASE}"
readonly BINARY="${DEST_DIR}/rust-analyzer"

verify() {
  echo "${BINARY_SHA256}  $1" | sha256sum --check --quiet
}

if [[ -f "${BINARY}" ]]; then
  verify "${BINARY}"
  echo "rust-analyzer ${RELEASE} is already installed at ${BINARY}"
  exit 0
fi

mkdir --parents "${DEST_DIR}"
TEMP_BINARY=$(mktemp --tmpdir="${DEST_DIR}")
trap 'rm --force "${TEMP_BINARY}"' EXIT

wget --quiet --output-document=- "${URL}" | gunzip > "${TEMP_BINARY}"
verify "${TEMP_BINARY}"
chmod 755 "${TEMP_BINARY}"
mv "${TEMP_BINARY}" "${BINARY}"
echo "rust-analyzer ${RELEASE} installed at ${BINARY}"
