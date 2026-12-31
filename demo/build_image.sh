#!/usr/bin/env bash
#
# Builds the demonstration image, mimir-demo by default.
#
#   ./build_image.sh [tag]
#
# Building downloads the 67 GB image that contains the old GCC; using the result does not.
set -o errexit
set -o nounset

cd "$(dirname "${BASH_SOURCE[0]}")/.."
DOCKER_BUILDKIT=1 docker build --file demo/Dockerfile --tag "${1:-mimir-demo}" .
