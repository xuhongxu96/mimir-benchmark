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

pushd "${TMP}"
echo "${TMP}"
readonly START_TIME=$(date +%s)
java ${JVM_FLAGS:=''} -jar "/tmp/binaries/perses_deploy.jar" ${PERSES_FLAGS:=''} \
  --query-caching false \
  --enable-latra false \
  --enable-trec false \
  --mimir-node-count-to-use-1by1 10 \
  --enable-reducing-regular-rule-node true \
  --enable-reducing-kleene-and-optional-node true \
  --mimir-further-reduce-nodes-with-zeroed-out-degree false \
  --enable-mimir true \
  --mimir-reduction-algorithm FINER_DAG_AS_LIST \
  --default-list-minimizer-for-kleene dfs \
  --test-script "${TMP_TEST_SCRIPT}" \
  --input-file "${TMP_SOURCE_FILE}" \
  --output-dir "${TMP}" \
  --threads "${THREADS}" \

# --profile-program-size-trend size_trend/FINER_DAG_AS_LIST-dfs.program-size-trend.csv \
# --profile-for-reduction-progress-differential-analysis FINER_DAG_AS_LIST-dfs-differential-analysis-data.yaml \

readonly RET_CODE="$?"
readonly END_TIME=$(date +%s)

summarize_results "${TMP_SOURCE_FILE}"
popd

exit "${RET_CODE}"
