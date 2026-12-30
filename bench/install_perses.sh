#!/usr/bin/env bash

# Clones the Perses branch that was measured into ./perses, where perses_benchmark.py builds it.

set -o errexit
set -o nounset
set -o pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
if [[ ! -d perses ]]; then
  git clone --branch mimir https://github.com/xuhongxu96/perses.git perses
fi
# build-binaries.sh stages the jars here but does not create it.
mkdir -p perses/bin
