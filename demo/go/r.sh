#!/usr/bin/env bash
# Interesting if the division is the only error that the Go compiler reports.
out=$(go build -o /dev/null prog.go 2>&1) && exit 1
[[ $(grep -c "^./prog.go" <<< "$out") == 1 ]] && grep -q "division by zero" <<< "$out"
