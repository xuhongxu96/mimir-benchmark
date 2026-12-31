#!/usr/bin/env bash

# `timeout` kills only the go command, not a compiler that it started and that hangs or keeps
# allocating; these limits reach the compiler too.
ulimit -t 60
ulimit -v 8000000

set -o nounset
set -o pipefail

readonly FILE="prog.go"

# Releases baked into the reduction image; see docker/go/Dockerfile.
readonly GO_ROOT="${GO_ROOT:-/opt/go}"
readonly GO_BUGGY="1.16"
readonly GO_CORRECT="1.17"

export GO111MODULE=off CGO_ENABLED=0 GOTOOLCHAIN=local GOFLAGS=

# Exit 100, not 1: a missing compiler is not an uninteresting program.
for version in "${GO_BUGGY}" "${GO_CORRECT}"; do
  if [[ ! -x "${GO_ROOT}/${version}/bin/go" ]]; then
    echo "no such go: ${GO_ROOT}/${version}/bin/go"
    exit 100
  fi
done

build() {
  GOROOT="${GO_ROOT}/$1" GOCACHE="${GO_ROOT}/$1/cache" \
    timeout -s 9 30 "${GO_ROOT}/$1/bin/go" build -o /dev/null "${FILE}" 2>&1
}

if output=$(build "${GO_BUGGY}"); then
  exit 1
fi
if ! grep --quiet --extended-regexp 'Expand calls interface data problem|panic during expand calls' <<< "${output}"; then
  exit 1
fi

build "${GO_CORRECT}" > /dev/null || exit 1
