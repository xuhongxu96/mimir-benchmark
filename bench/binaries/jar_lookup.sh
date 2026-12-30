#!/usr/bin/env bash
#
# Sourced by the reducer wrappers. Resolves a deploy jar without assuming where it is.
#
# The jars are not in one place: inside the benchmark container they are at /tmp/binaries
# (perses_benchmark.py mounts the Perses bin/ there, and the update_*.sh scripts symlink
# them there out of bazel-bin), while on the host they are in the Perses checkout this repo
# clones -- perses/bin, or straight out of its bazel-bin. Hardcoding /tmp/binaries made every
# wrapper unrunnable on the host -- and silently, which is how run_delta.sh came to hang there
# on an empty token count.

readonly JAR_LOOKUP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# The bazel-bin path is passed in because it is not derivable from the staged name: ppr's
# jar is built as ppr/src/org/perses/ppr/main_deploy.jar but staged as ppr_deploy.jar.
#
# Usage: jar=$(find_jar <staged-name> [<bazel-bin-relative-path> ...])
find_jar() {
  local jar_name=$1
  shift
  local dir

  # An explicit PERSES_JAR_DIR is authoritative: if the jar is not there, fail rather
  # than fall through and quietly run a different jar than the caller asked for.
  if [[ -n "${PERSES_JAR_DIR:-}" ]]; then
    if [[ -f "${PERSES_JAR_DIR}/${jar_name}" ]]; then
      echo "${PERSES_JAR_DIR}/${jar_name}"
      return 0
    fi
    return 1
  fi

  if [[ -f "/tmp/binaries/${jar_name}" ]]; then
    echo "/tmp/binaries/${jar_name}"
    return 0
  fi

  # On the host the jars come from the Perses checkout install_perses.sh clones beside this
  # tree, where scripts/build-binaries.sh stages them. This repo is not a bazel workspace, so
  # there is nothing to ask bazelisk about here -- only in there.
  local perses_root
  perses_root=$(cd "${JAR_LOOKUP_DIR}/.." && pwd)/perses
  if [[ -f "${perses_root}/bin/${jar_name}" ]]; then
    echo "${perses_root}/bin/${jar_name}"
    return 0
  fi

  # Only now is bazelisk required: it is absent from the benchmark image, but there the jar is
  # already at /tmp/binaries, so this is host-only. Ask from inside the Perses checkout --
  # `bazelisk info workspace` resolves the workspace from the *current* directory, and neither
  # this repo nor the temp dir a wrapper runs in is one.
  command -v bazelisk > /dev/null || return 1
  local root
  root=$(cd "${perses_root}" 2> /dev/null && bazelisk info workspace 2> /dev/null) || return 1
  [[ -n "${root}" ]] || return 1

  local rel
  for rel in "$@"; do
    if [[ -f "${root}/bazel-bin/${rel}" ]]; then
      echo "${root}/bazel-bin/${rel}"
      return 0
    fi
  done
  return 1
}

# Same, but fails loudly. A wrapper that cannot find its jar must not carry on and report
# a successful reduction of nothing.
require_jar() {
  local jar_name=$1
  local jar
  if ! jar=$(find_jar "$@"); then
    echo "ERROR: ${jar_name} not found." >&2
    echo "       Looked in \${PERSES_JAR_DIR}, /tmp/binaries, perses/bin, and (via" >&2
    echo "       bazelisk info workspace) perses/bazel-bin." >&2
    echo "       Build it with perses/scripts/build-binaries.sh." >&2
    return 1
  fi
  echo "${jar}"
}
