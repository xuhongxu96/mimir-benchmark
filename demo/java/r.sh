#!/usr/bin/env bash
# Interesting if the program compiles and javac warns about the division.
out=$(javac -Xlint:divzero -d . Prog.java 2>&1) || exit 1
grep -q "division by zero" <<< "$out"
