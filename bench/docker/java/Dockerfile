# Reduction image for macrobenchmarks/java.
#
# The 23 Java benchmarks each trigger a bug in a specific toolchain -- a pinned Checker
# Framework release run under JDK 8, javac from a specific JDK, or NullAway applied as an
# Error Prone plugin via Gradle under JDK 21. Every oracle reaches its toolchain purely
# through an environment variable (JDK8_DIR, CHECKER_3_0_1, GRADLE_DIR, ...), so this image
# bakes all of them under /opt/java-bench and sets those variables to match. Nothing has to
# be sourced and no r.sh is rewritten.
#
# The nullaway-* builds pull Error Prone and NullAway from Maven Central; warm_gradle_cache.sh
# downloads that dependency set at build time into a baked GRADLE_USER_HOME, so a reduction
# resolves from cache instead of the network. See docker/java/README.md.
#
# Build with ./build_image.sh; verify with ./test_oracles.sh.

FROM ubuntu:22.04

# python3: run_benchmark.py, patch_oracle.py run inside the container.
# git: no longer needed; drop it at the next image rebuild.
# curl/unzip: install_toolchains.sh fetches the JDKs, Gradle and Checker dists.
# The JDKs are self-contained; nothing else from apt is needed to run javac or the checkers.
RUN apt-get update \
  && apt-get install --yes --no-install-recommends \
    ca-certificates \
    curl \
    git \
    python3 \
    unzip \
  && rm -rf /var/lib/apt/lists/*

ENV JAVA_BENCH_ROOT=/opt/java-bench

# The env vars the oracles read. JDK*_DIR / GRADLE_DIR are named by setup_env_for_sourcing.sh;
# the CHECKER_* names are exactly what the checkerframework-* r.sh scripts read (note the
# checkerframework-691 oracle reads CHECKER_1_9_13, and CHECKER_3_12 has no trailing _0).
# GRADLE_RO_DEP_CACHE is the pre-downloaded, read-only dependency cache the nullaway builds
# resolve from; GRADLE_USER_HOME is deliberately left unset so it defaults to the writable
# $HOME/.gradle (HOME=/tmp under the harness) -- Gradle chmods files there, which it cannot do
# in the root-owned baked cache when the reduction runs as an arbitrary host uid.
ENV JDK8_DIR=${JAVA_BENCH_ROOT}/jdk8 \
    JDK17_DIR=${JAVA_BENCH_ROOT}/jdk17 \
    JDK21_DIR=${JAVA_BENCH_ROOT}/jdk21 \
    GRADLE_DIR=${JAVA_BENCH_ROOT}/gradle \
    GRADLE_RO_DEP_CACHE=${JAVA_BENCH_ROOT}/gradle-warm/caches \
    CHECKER_1_9_11=${JAVA_BENCH_ROOT}/checkerframework-1.9.11 \
    CHECKER_1_9_13=${JAVA_BENCH_ROOT}/checkerframework-1.9.13 \
    CHECKER_2_1_10=${JAVA_BENCH_ROOT}/checkerframework-2.1.10 \
    CHECKER_3_0_1=${JAVA_BENCH_ROOT}/checkerframework-3.0.1 \
    CHECKER_3_6_0=${JAVA_BENCH_ROOT}/checkerframework-3.6.0 \
    CHECKER_3_7_1=${JAVA_BENCH_ROOT}/checkerframework-3.7.1 \
    CHECKER_3_12=${JAVA_BENCH_ROOT}/checkerframework-3.12.0 \
    CHECKER_3_35_0=${JAVA_BENCH_ROOT}/checkerframework-3.35.0 \
    CHECKER_3_36_0=${JAVA_BENCH_ROOT}/checkerframework-3.36.0 \
    CHECKER_3_42_0=${JAVA_BENCH_ROOT}/checkerframework-3.42.0

COPY install_toolchains.sh /usr/local/bin/install_toolchains.sh
# staged/ is normally empty and every payload is downloaded below. build_image.sh --prefetch
# pre-fills it on the host (with retries) so the build survives GitHub's flaky release CDN;
# install_toolchains.sh uses a staged file in place of the download whenever one is present.
COPY staged/ /staged/
# One payload per layer: a transient GitHub 504 on one download resumes from the last good
# layer on rebuild instead of refetching the JDKs and every Checker release again.
RUN install_toolchains.sh jdk8
RUN install_toolchains.sh jdk17
RUN install_toolchains.sh jdk21
RUN install_toolchains.sh gradle 8.13
RUN install_toolchains.sh checker 1.9.11
RUN install_toolchains.sh checker 1.9.13
RUN install_toolchains.sh checker 2.1.10
RUN install_toolchains.sh checker 3.0.1
RUN install_toolchains.sh checker 3.6.0
RUN install_toolchains.sh checker 3.7.1
RUN install_toolchains.sh checker 3.12.0
RUN install_toolchains.sh checker 3.35.0
RUN install_toolchains.sh checker 3.36.0
RUN install_toolchains.sh checker 3.42.0

# Warm the read-only dependency cache, drop Gradle's daemon-registry dir (recreated per run in
# the writable home), and make the kept cache world-readable/traversable for any host uid.
COPY warm_gradle_cache.sh /usr/local/bin/warm_gradle_cache.sh
RUN warm_gradle_cache.sh \
  && rm -rf "${JAVA_BENCH_ROOT}/gradle-warm/daemon" \
  && chmod -R a+rX "${JAVA_BENCH_ROOT}/gradle-warm"

WORKDIR /tmp
