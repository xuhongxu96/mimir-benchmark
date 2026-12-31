#!/usr/bin/env bash
# Interesting if the program compiles and GCC warns about the division.
out=$(gcc -c -Werror=implicit -o /dev/null prog.c 2>&1) || exit 1
grep -q "division by zero" <<< "$out"
