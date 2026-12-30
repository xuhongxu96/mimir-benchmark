#!/usr/bin/env bash

set -o pipefail
set -o nounset
set -o errexit
#set -o xtrace

#expect
# UNPATCHED r
# code to be reduced
# STAT FILE

#do
# run perses on file to be reduced with r, collect stats

readonly BINARY_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${BINARY_DIR}/run_common.sh"
source "${BINARY_DIR}/jar_lookup.sh"

PERSES_JAR=$(require_jar "perses_deploy.jar" "src/org/perses/perses_deploy.jar") || exit 1
readonly PERSES_JAR

# Perses refuses in-place reduction; the reduced file lands at OUT_DIR/<basename>.
readonly OUT_DIR="${TMP}/perses_output"
mkdir -p "${OUT_DIR}"

pushd "${TMP}"
readonly START_TIME=$(date +%s)
java ${JVM_FLAGS:=''} -jar "${PERSES_JAR}" ${PERSES_FLAGS:=''} \
  --test-script "${TMP_TEST_SCRIPT}" \
  --input-file "${TMP_SOURCE_FILE}" \
  --output-dir "${OUT_DIR}" \
  --threads "${THREADS}"

readonly RET_CODE="$?"
readonly END_TIME=$(date +%s)

summarize_results "${OUT_DIR}/${SOURCE_NAME}"
popd

exit "${RET_CODE}"
