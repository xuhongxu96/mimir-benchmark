#!/usr/bin/env bash
#
# Install one pinned Rust toolchain into ${RUSTC_ROOT}/<toolchain>.
#
# Toolchains are named as rustup names them -- "1.47.0" for a release, "nightly-2020-10-21"
# for a nightly -- so a benchmark's r.sh reads the same as the bug report it came from,
# even though rustup is not involved.
#
#   install_toolchain.sh 1.47.0
#   install_toolchain.sh nightly-2020-10-21
set -o errexit
set -o nounset
set -o pipefail

readonly RUSTC_ROOT="${RUSTC_ROOT:-/opt/rust}"
readonly TARGET="x86_64-unknown-linux-gnu"
readonly DIST="https://static.rust-lang.org/dist"

if [[ $# -ne 1 ]]; then
  echo "usage: $(basename "$0") <toolchain>" >&2
  exit 2
fi
readonly TOOLCHAIN="$1"

# A nightly is published under dist/<date>/ and versioned "nightly"; a release lives
# directly under dist/ and is versioned by its number.
case "${TOOLCHAIN}" in
  nightly-*)
    base_url="${DIST}/${TOOLCHAIN#nightly-}"
    version="nightly"
    ;;
  *)
    base_url="${DIST}"
    version="${TOOLCHAIN}"
    ;;
esac

readonly PREFIX="${RUSTC_ROOT}/${TOOLCHAIN}"
work_dir="$(mktemp -d)"
readonly WORK_DIR="${work_dir}"
trap 'rm -rf "${WORK_DIR}"' EXIT

# rustc and rust-std only. The combined rust-<version> tarball also carries cargo,
# rust-docs and rls; no oracle in macrobenchmarks/rust invokes any of them, and rust-docs alone
# outweighs both components that are actually needed.
for component in rustc rust-std; do
  tarball="${component}-${version}-${TARGET}.tar.gz"
  curl --silent --show-error --fail --location --retry 5 --retry-delay 2 \
    --output "${WORK_DIR}/${tarball}" "${base_url}/${tarball}"
  tar --extract --gzip --file "${WORK_DIR}/${tarball}" --directory "${WORK_DIR}"
  "${WORK_DIR}/${component}-${version}-${TARGET}/install.sh" \
    --prefix="${PREFIX}" --disable-ldconfig
done

# Man pages and the bundled HTML book are a third of the installed size, and nothing in
# the reduction pipeline reads them.
rm -rf "${PREFIX}/share"

# Fail the build here rather than at reduction time: a toolchain that unpacked but cannot
# run is indistinguishable, from an oracle's point of view, from an uninteresting program.
"${PREFIX}/bin/rustc" --version
