#!/usr/bin/env bash
# Interesting if the program compiles and rustc warns about the division.
out=$(rustc --crate-type lib --emit mir -W unconditional_panic -o prog.mir prog.rs 2>&1) || exit 1
grep -q "this operation will panic at runtime" <<< "$out"
