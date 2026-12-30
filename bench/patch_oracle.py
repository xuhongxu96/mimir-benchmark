#!/usr/bin/env python3
"""Print a test script with a stanza prepended that timestamps every oracle query.

The stanza appends the current time to ${REDUCTION_STAT_FILE} on each invocation, so a
reduction's query rate can be reconstructed afterwards. It has to land *after* the
shebang, not before it, or the kernel no longer recognises the script's interpreter.
"""

import sys

PATCH = """
readonly REDUCTION_STAT_FILE=${REDUCTION_STAT_FILE:-""}
if [[ -n "${REDUCTION_STAT_FILE}" ]] ; then
  date +%Y%m%d_%H%M%S_%Z >> "${REDUCTION_STAT_FILE}"
fi
"""


def patch_oracle(lines):
    """Insert PATCH after the shebang, or at the very top when there is none."""
    if lines and lines[0].startswith("#!"):
        return [lines[0], PATCH, *lines[1:]]
    return [PATCH, *lines]


def main(file):
    with open(file) as f:
        lines = f.readlines()
    for line in patch_oracle(lines):
        print(line, end="")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Need arguments for file to patch")
    else:
        main(sys.argv[1])
