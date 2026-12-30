"""Makes a multi-file Java subject reducible by a harness that hands the reducer one file.

The reducer sees only the subject's primary file. The generated oracle puts each candidate back into
a fresh copy of the project and runs the original oracle there, so the other files stay unreduced.
"""
import re
import shutil
from pathlib import Path

ORACLE = """#!/usr/bin/env bash
set -o nounset
work=$(mktemp -d ./project.XXXXXX)
trap 'rm -rf "${{work}}"' EXIT
cp -r "{project}/." "${{work}}"
cp "{name}" "${{work}}/{source}"
cd "${{work}}" && ./r.sh
status=$?
cd ..
exit ${{status}}
"""


def make_project_subject(subject: Path, destination: Path, subject_in_container: str) -> None:
    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir(parents=True)
    source = re.search(r"^source_file=(\S+)", (subject / "info.properties").read_text(), re.M)[1]
    name = Path(source).name
    shutil.copy(subject / source, destination / name)
    (destination / "info.properties").write_text(f"source_file={name}\nscript_file=r.sh\n")
    script = destination / "r.sh"
    script.write_text(ORACLE.format(project=subject_in_container, name=name, source=source))
    script.chmod(0o755)
