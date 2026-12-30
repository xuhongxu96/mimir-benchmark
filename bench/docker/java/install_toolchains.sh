#!/usr/bin/env bash
#
# Install every toolchain the macrobenchmarks/java oracles reach through an env var, into
# ${JAVA_BENCH_ROOT} (default /opt/java-bench). Run once, inside the Dockerfile.
#
# The versions here are the single source of truth for the image and match the repo's own
# install_*.sh (JDK 8u412, 17.0.9, 21.0.2; Gradle 8.13; the ten Checker Framework releases
# the checkerframework-* benchmarks pin). The oracles reference these only as
# ${JDK8_DIR}/bin/java, ${CHECKER_3_0_1}/checker.jar, etc., so the layout below plus the
# matching ENV block in the Dockerfile is all they need.
set -o errexit
set -o nounset
set -o pipefail

readonly ROOT="${JAVA_BENCH_ROOT:-/opt/java-bench}"
mkdir -p "${ROOT}"

# A JDK tarball unpacks to a single top-level dir; move its contents into ${ROOT}/<name>.
install_jdk() {
  local name=$1 url=$2
  local dest="${ROOT}/${name}"
  echo ">>> ${name} <- ${url}"
  local tmp
  tmp="$(mktemp -d)"
  local staged="/staged/${name}.tar.gz"
  if [[ -f "${staged}" ]]; then
    cp "${staged}" "${tmp}/jdk.tar.gz"
  else
    curl --silent --show-error --fail --location --retry 8 --retry-delay 5 --retry-all-errors --connect-timeout 30 \
      --output "${tmp}/jdk.tar.gz" "${url}"
  fi
  tar --extract --gzip --file "${tmp}/jdk.tar.gz" --directory "${tmp}"
  local top
  top="$(find "${tmp}" -maxdepth 1 -mindepth 1 -type d)"
  mkdir -p "${dest}"
  mv "${top}"/* "${dest}/"
  rm -rf "${tmp}"
  # Fail the build here rather than at reduction time: a JDK that unpacked but cannot run is
  # indistinguishable, to an oracle, from a program that simply does not trigger the bug.
  "${dest}/bin/java" -version
}

install_gradle() {
  local version=$1
  local dest="${ROOT}/gradle"
  echo ">>> gradle ${version}"
  local tmp
  tmp="$(mktemp -d)"
  local staged="/staged/gradle-${version}-bin.zip"
  if [[ -f "${staged}" ]]; then
    cp "${staged}" "${tmp}/gradle.zip"
  else
    curl --silent --show-error --fail --location --retry 8 --retry-delay 5 --retry-all-errors --connect-timeout 30 \
      --output "${tmp}/gradle.zip" \
      "https://services.gradle.org/distributions/gradle-${version}-bin.zip"
  fi
  unzip -q "${tmp}/gradle.zip" -d "${tmp}"
  mkdir -p "${dest}"
  mv "${tmp}/gradle-${version}"/* "${dest}/"
  rm -rf "${tmp}"
  # Gradle needs a JVM to report its version; jdk21 is installed before this step.
  JAVA_HOME="${ROOT}/jdk21" "${dest}/bin/gradle" --version
}

# Keep only the runtime jars; the javadoc/source jars are large and no oracle loads them.
install_checker() {
  local version=$1
  local dest="${ROOT}/checkerframework-${version}"
  echo ">>> checker-framework ${version}"
  local tmp
  tmp="$(mktemp -d)"
  # GitHub's release CDN throws intermittent 504s; a copy pre-staged on the host (see
  # build_image.sh) is used when present so a flaky build finishes deterministically.
  local staged="/staged/checker-framework-${version}.zip"
  if [[ -f "${staged}" ]]; then
    cp "${staged}" "${tmp}/ck.zip"
  else
    curl --silent --show-error --fail --location --retry 8 --retry-delay 5 --retry-all-errors --connect-timeout 30 \
      --output "${tmp}/ck.zip" \
      "https://github.com/typetools/checker-framework/releases/download/checker-framework-${version}/checker-framework-${version}.zip"
  fi
  unzip -q "${tmp}/ck.zip" -d "${tmp}"
  local distdir="${tmp}/checker-framework-${version}/checker/dist"
  [[ -d "${distdir}" ]] || {
    echo "no dist dir in checker ${version}" >&2
    exit 1
  }
  mkdir -p "${dest}"
  local jar base
  for jar in "${distdir}"/*.jar; do
    base="$(basename "${jar}")"
    case "${base}" in
      *-javadoc.jar | *-source.jar) continue ;;
    esac
    cp "${jar}" "${dest}/"
  done
  [[ -f "${dest}/checker.jar" ]] || {
    echo "checker ${version}: no checker.jar" >&2
    exit 1
  }
  rm -rf "${tmp}"
}

readonly JDK8_URL="https://github.com/adoptium/temurin8-binaries/releases/download/jdk8u412-b08/OpenJDK8U-jdk_x64_linux_hotspot_8u412b08.tar.gz"
readonly JDK17_URL="https://github.com/adoptium/temurin17-binaries/releases/download/jdk-17.0.9%2B9/OpenJDK17U-jdk_x64_linux_hotspot_17.0.9_9.tar.gz"
readonly JDK21_URL="https://github.com/adoptium/temurin21-binaries/releases/download/jdk-21.0.2%2B13/OpenJDK21U-jdk_x64_linux_hotspot_21.0.2_13.tar.gz"

# Dispatch so the Dockerfile can install one payload per RUN layer: a transient GitHub 504 on
# one download then resumes from the last good layer instead of refetching everything.
#   install_toolchains.sh jdk8|jdk17|jdk21|gradle|checker <arg>
#   install_toolchains.sh all
one() {
  case "$1" in
    jdk8) install_jdk jdk8 "${JDK8_URL}" ;;
    jdk17) install_jdk jdk17 "${JDK17_URL}" ;;
    jdk21) install_jdk jdk21 "${JDK21_URL}" ;;
    gradle) install_gradle "${2:-8.13}" ;;
    checker) install_checker "${2:?checker version required}" ;;
    *)
      echo "unknown payload: $1" >&2
      exit 2
      ;;
  esac
}

if [[ $# -eq 0 || "$1" == all ]]; then
  one jdk8
  one jdk17
  one jdk21
  one gradle 8.13
  for v in 1.9.11 1.9.13 2.1.10 3.0.1 3.6.0 3.7.1 3.12.0 3.35.0 3.36.0 3.42.0; do
    one checker "${v}"
  done
  echo "All toolchains installed under ${ROOT}."
else
  one "$@"
fi
