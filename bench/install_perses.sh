#!/usr/bin/env bash

# Clones the Perses branch that was measured into ./perses, where perses_benchmark.py builds it.

set -o errexit
set -o nounset
set -o pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
if [[ ! -d perses ]]; then
  git clone --branch mimir git@github.com:xuhongxu96/perses-private.git perses
fi
# The branch pins a commit of public/ that only the fork has, not the URL in .gitmodules.
git -C perses submodule init public
git -C perses config submodule.public.url git@github.com:xuhongxu96/perses.git
git -C perses submodule update public
