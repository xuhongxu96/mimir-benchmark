"""Copies a C or Java subject with an oracle that also logs whether each candidate compiles.

Every query appends one line: <accepted 0|1> <oracle ms> <compiles 0|1> <why it does not>.
For C the last field lists the names used but not declared; for Java, the kinds of compile error.
The original oracle decides the verdict unchanged, so a run makes the same queries as an
uninstrumented one, only more slowly; its times must not be compared with timed runs.
"""
import re
import shutil
from pathlib import Path

C_CHECK = r"""
mechanism_dangling=$(timeout -s 9 20 clang-7.1.0 -fsyntax-only -Wno-everything \
  -Wimplicit-function-declaration -Wno-error -ferror-limit=0 -fno-caret-diagnostics \
  small.c 2>&1 > /dev/null; echo "exit=$?")
mechanism_compiles=0
[[ "${mechanism_dangling}" == *"exit=0" ]] && mechanism_compiles=1
mechanism_names=$(grep -oE "(undeclared identifier|unknown type name|implicit declaration of function|implicitly declaring library function|no member named|use of undeclared label) '[^']+'" \
  <<< "${mechanism_dangling}" | grep -oE "'[^' ]+" | tr -d "'" | sort -u | head -200 | paste -sd, -)
"""
# The checker's own javac without its annotation processor, i.e. whether the Java is valid at all.
JAVA_CHECK = r"""
mkdir -p mechanism_classes
mechanism_output=$(PATH="${JDK8_DIR}/bin:${PATH}" JAVA_HOME="${JDK8_DIR}" timeout -s 9 60 \
  "${JDK8_DIR}/bin/java" -jar "${@CHECKER@}/checker.jar" -proc:none -Xmaxerrs 100000 -nowarn \
  -d mechanism_classes @SOURCE@ 2>&1; echo "exit=$?")
rm -rf mechanism_classes
mechanism_compiles=0
[[ "${mechanism_output}" == *"exit=0" ]] && mechanism_compiles=1
mechanism_names=$(grep -oE "error: .*|symbol: +[a-z]+" <<< "${mechanism_output}" | sed -E \
  -e 's/^symbol: +/undeclared-/' \
  -e 's/.*(package .* does not exist|static import only).*/undeclared-import/' \
  -e 's/.*cannot find symbol.*/undeclared/' \
  -e 's/.*(does not override abstract method|does not override or implement a method).*/override/' \
  -e 's/.*(expected|illegal start|not a statement|reached end of file|without).*/syntax/' \
  -e 's/.*missing return.*/missing-return/' \
  -e 's/.*might .*been .*/initialization/' \
  -e 's/.*(cannot be applied|no suitable|incompatible types|cannot be converted|bad operand).*/type/' \
  -e 's/^error: (.{0,40}).*/other:\1/' | tr ' ,' '__' | sort -u | head -20 | paste -sd, -)
"""
FINISH = r"""
mechanism_start=$(date +%s%N)
trap 'mechanism_exit=$?; mechanism_accepted=0; [[ ${mechanism_exit} == 0 ]] && mechanism_accepted=1; echo "${mechanism_accepted} $(( ($(date +%s%N) - mechanism_start) / 1000000 )) ${mechanism_compiles} ${mechanism_names:--}" >> "@LOG@"; exit ${mechanism_exit}' EXIT
"""


def instrument(subject: Path, destination: Path, log_in_container: str) -> None:
    if destination.exists():
        shutil.rmtree(destination)
    source = re.search(r"^source_file=(\S+)", (subject / "info.properties").read_text(), re.M)[1]
    destination.mkdir(parents=True)
    for name in (source, "info.properties"):
        shutil.copy(subject / name, destination / name)
    oracle = (subject / "r.sh").read_text()
    shebang, rest = oracle.split("\n", 1)
    if not shebang.startswith("#!"):
        raise ValueError(f"{subject}/r.sh does not start with a shebang")
    if source.endswith(".java"):
        checker = re.search(r"\$\{(CHECKER_\w+)\}/checker\.jar", oracle)[1]
        check = JAVA_CHECK.replace("@CHECKER@", checker).replace("@SOURCE@", source)
    else:
        check = C_CHECK
    script = destination / "r.sh"
    script.write_text(shebang + check + FINISH.replace("@LOG@", log_in_container) + rest)
    script.chmod(0o755)
