#!/usr/bin/env bash
#
# Pre-populate the Gradle dependency cache the nullaway-* benchmarks need, so their oracle
# never has to reach Maven Central mid-reduction.
#
# Each nullaway benchmark's build.gradle applies the net.ltgt.errorprone 4.0.1 plugin and
# pulls error_prone_core 2.29.0 plus one com.uber.nullaway version. This synthesises the same
# dependency set (one throwaway project per distinct nullaway version) and runs `compileJava`
# so Gradle downloads the plugin, the annotation processors, and every transitive artifact
# into ${GRADLE_USER_HOME}. At reduction time the real builds resolve entirely from there.
#
# The trivial source compiles clean under NullAway (its AnnotatedPackages does not cover the
# warmer's package), so a warm run also exercises the full annotation-processing path. A
# nonzero exit is tolerated per version -- resolution, hence the download, happens before any
# compile error -- but the cache is asserted non-empty for every version at the end.
set -o nounset
set -o pipefail

readonly ROOT="${JAVA_BENCH_ROOT:-/opt/java-bench}"
export JAVA_HOME="${ROOT}/jdk21"
# Warm into a build-time home. Only its caches/modules-2 (the downloaded artifacts) is kept,
# and it is exposed at reduction time through GRADLE_RO_DEP_CACHE -- a read-only cache Gradle
# never chmods, so the build's root ownership does not clash with the reduction's host uid.
export GRADLE_USER_HOME="${ROOT}/gradle-warm"
# The image sets GRADLE_RO_DEP_CACHE to this same tree for reduction time. It must not be
# active while warming, or once the first version populates the cache Gradle sees its
# read-only cache and its writable home as one directory and fails every later resolve.
unset GRADLE_RO_DEP_CACHE
readonly GRADLE="${ROOT}/gradle/bin/gradle"

# Distinct com.uber.nullaway versions across the eight nullaway-* benchmarks.
readonly NULLAWAY_VERSIONS=(0.3.0 0.4.6 0.7.3 0.7.5 0.10.11 0.10.16)
readonly ERRORPRONE_CORE=2.29.0
readonly ERRORPRONE_PLUGIN=4.0.1

warm_one() {
  local nullaway=$1
  local proj
  proj="$(mktemp -d)"
  mkdir -p "${proj}/src/main/java/com/warm"

  cat > "${proj}/settings.gradle" << EOF
rootProject.name = 'warm'
EOF

  cat > "${proj}/build.gradle" << EOF
plugins {
    id 'java'
    id 'net.ltgt.errorprone' version '${ERRORPRONE_PLUGIN}'
}
repositories { mavenCentral() }
dependencies {
    compileOnly 'com.uber.nullaway:nullaway:${nullaway}'
    annotationProcessor 'com.uber.nullaway:nullaway:${nullaway}'
    compileOnly 'com.google.errorprone:error_prone_core:${ERRORPRONE_CORE}'
    annotationProcessor 'com.google.errorprone:error_prone_core:${ERRORPRONE_CORE}'
}
import net.ltgt.gradle.errorprone.CheckSeverity
sourceCompatibility = '1.8'
tasks.withType(JavaCompile) {
    options.errorprone {
        disableAllChecks = true
        check('NullAway', CheckSeverity.ERROR)
        option('NullAway:AnnotatedPackages', 'com.example')
    }
}
EOF

  cat > "${proj}/src/main/java/com/warm/Warm.java" << EOF
package com.warm;
public class Warm {}
EOF

  echo ">>> warming gradle cache for nullaway ${nullaway}"
  (cd "${proj}" && "${GRADLE}" --no-daemon --console=plain compileJava) \
    || echo "    (compile exit nonzero for ${nullaway}; dependencies were still resolved)"
  rm -rf "${proj}"
}

for v in "${NULLAWAY_VERSIONS[@]}"; do
  warm_one "${v}"
done

# The plugin marker and every nullaway version must now be in the cache, or the offline
# reduction they exist to serve would silently fall back to the network (or fail).
fail=0
for v in "${NULLAWAY_VERSIONS[@]}"; do
  if ! find "${GRADLE_USER_HOME}" -name "nullaway-${v}.jar" | grep -q .; then
    echo "ERROR: nullaway-${v}.jar not in ${GRADLE_USER_HOME}" >&2
    fail=1
  fi
done
if ! find "${GRADLE_USER_HOME}" -path "*net.ltgt.errorprone*" | grep -q .; then
  echo "ERROR: errorprone gradle plugin not cached" >&2
  fail=1
fi
[[ "${fail}" -eq 0 ]] || exit 1
echo "Gradle cache warmed under ${GRADLE_USER_HOME}."
