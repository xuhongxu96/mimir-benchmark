#!/usr/bin/env bash
#
# Reduces one demonstration program without and with Mimir, and compares the two runs.
#
#   ./compare.sh c                          # or java, rust, go, gcc-71626
#   ./compare.sh c --enable-web-ui true     # further options go to Perses
#
# The reduced programs, the logs and every candidate (progress.txt) are kept in results/.
set -o errexit
set -o nounset
set -o pipefail

cd "$(dirname "${BASH_SOURCE[0]}")"
readonly PERSES_JAR="${PERSES_JAR:-perses_deploy.jar}"

if [[ $# -eq 0 || ! -x "$1/r.sh" ]]; then
  sed -n '3,8p' "$(basename "$0")"
  exit 2
fi
readonly SUBJECT="$1"
shift

source_file=$(find "${SUBJECT}" -maxdepth 1 -type f ! -name r.sh -printf '%f\n')
readonly SOURCE_FILE="${source_file}"
rm -rf "results/${SUBJECT}"

printf '%-14s %8s %9s %8s\n' "" queries seconds tokens
for config in perses mimir; do
  directory="results/${SUBJECT}/${config}"
  mkdir -p "${directory}"
  # The number of queries depends on the number of threads, which is by default that of the machine.
  options=(--threads 1)
  if [[ "${config}" == mimir ]]; then
    options+=(--alg mimir)
  fi
  start=$(date +%s)
  if ! java -jar "${PERSES_JAR}" "${options[@]}" \
    --test-script "${SUBJECT}/r.sh" --input-file "${SUBJECT}/${SOURCE_FILE}" \
    --output-dir "${directory}" --progress-dump-file "${directory}/progress.txt" \
    "$@" > "${directory}/log.txt" 2>&1; then
    tail -20 "${directory}/log.txt"
    exit 1
  fi
  queries=$(grep -oP 'Test script execution count: \K\d+' "${directory}/log.txt")
  tokens=$(grep -oP 'Reduction ratio is \K\d+' "${directory}/log.txt" | tail -1)
  printf '%-14s %8d %9d %8d\n' "${config}" "${queries}" "$(($(date +%s) - start))" "${tokens}"
done

echo
echo "Reduced program (results/${SUBJECT}/mimir/${SOURCE_FILE}):"
# Perses leaves white space where it deleted tokens.
grep -v '^[[:space:]]*$' "results/${SUBJECT}/mimir/${SOURCE_FILE}" | sed -E 's/([^ ]) +/\1 /g'
