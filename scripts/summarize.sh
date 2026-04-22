#!/usr/bin/env bash
set -euo pipefail

for dir in result_260420/*/; do
  folder="$(basename "$dir")"
  ./convert_result_to_csv.py -d "$dir"* -o "${folder}.csv"
done
