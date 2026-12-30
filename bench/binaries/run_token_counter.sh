#!/usr/bin/env bash

set -o pipefail
set -o nounset
set -o errexit
#set -o xtrace

#expect
# code to count token of

#do
# run token counter on given file

if [ $# -le 0 ]; then
  echo "Expect arguments $0 SOURCE_FILE"
  exit 1
fi

readonly BINARY_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
readonly SOURCE_FILE=$1
source "${BINARY_DIR}/jar_lookup.sh"

jar=$(require_jar "token_counter_deploy.jar" \
  "src/org/perses/token_counter_deploy.jar") || exit 1
readonly jar

# Check the status explicitly. `readonly RET_CODE="$?"` on the line after an assignment
# reads the status of the assignment, not of java -- and under errexit the script would
# already have aborted, so the old code could never report a java failure.
if ! OUTPUT=$(java -jar "${jar}" "${SOURCE_FILE}"); then
  echo "ERROR: ${jar} failed on ${SOURCE_FILE}" >&2
  exit 1
fi

echo "${OUTPUT}" | tail -n 1
