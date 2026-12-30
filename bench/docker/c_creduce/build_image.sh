#!/usr/bin/env bash

set -o errexit
set -o nounset
set -o pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
docker build --tag "${1:-cnsun/perses:c_creduce_v1}" .
