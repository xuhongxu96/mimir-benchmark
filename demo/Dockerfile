# The demonstration of Mimir: Perses, four language servers, the compilers of the small
# demonstration programs, and the one old compiler that the real bug needs. The full evaluation is
# not in here; it runs in the images described in the README, the largest of which has 67 GB.
#
# Build with ./build_image.sh.

FROM ubuntu:22.04 AS perses
RUN apt-get update \
  && apt-get install --yes --no-install-recommends \
    build-essential ca-certificates curl git openjdk-21-jdk-headless python3 unzip zip \
  && curl --silent --show-error --fail --location --output /usr/local/bin/bazelisk \
    https://github.com/bazelbuild/bazelisk/releases/latest/download/bazelisk-linux-amd64 \
  && chmod +x /usr/local/bin/bazelisk
ARG PERSES_COMMIT=cadc2c8c7
RUN git clone --branch mimir https://github.com/xuhongxu96/perses.git /perses \
  && cd /perses \
  && git checkout --quiet "${PERSES_COMMIT}" \
  && bazelisk build //src/org/perses:perses_deploy.jar \
  && cp bazel-bin/src/org/perses/perses_deploy.jar /perses_deploy.jar

FROM cnsun/perses:perses_part_54_name_clang_trunk AS old_gcc

FROM ubuntu:22.04
RUN apt-get update \
  && apt-get install --yes --no-install-recommends \
    ca-certificates curl file gcc git less libc6-dev openjdk-21-jdk-headless python3 unzip vim-tiny wget \
  && rm -rf /var/lib/apt/lists/*

COPY bench/docker/rust/install_toolchain.sh /tmp/install_rust.sh
RUN RUSTC_ROOT=/opt/rust /tmp/install_rust.sh 1.75.0
COPY bench/docker/go/install_toolchain.sh /tmp/install_go.sh
RUN GO_ROOT=/opt/go /tmp/install_go.sh 1.27.5 174b28eaedab04ef98bf14ee72d24122d14f66fcde618c76028b61d9f88fff91
ENV PATH="/opt/rust/1.75.0/bin:/opt/go/1.27.5/bin:${PATH}" GOTOOLCHAIN=local

COPY bench/install_clangd.sh bench/install_jdtls.sh bench/install_rust_analyzer.sh bench/install_gopls.sh /opt/servers/
COPY bench/binaries/start_jdtls.sh /opt/servers/binaries/
ENV JDK21_DIR=/usr/lib/jvm/java-21-openjdk-amd64
RUN cd /opt/servers \
  && ./install_clangd.sh && ./install_jdtls.sh && ./install_rust_analyzer.sh && ./install_gopls.sh \
  && rm -rf /root/go /root/.cache/go-build
# start_jdtls.sh finds the server relative to itself, so it cannot be a link.
RUN ln -s /opt/servers/binaries/clangd-18/bin/clangd /usr/local/bin/clangd \
  && ln -s /opt/servers/binaries/clangd-18/bin/clangd /usr/local/bin/clangd-18 \
  && ln -s /opt/servers/binaries/rust-analyzer-2026-12-21/rust-analyzer /usr/local/bin/ \
  && ln -s /opt/servers/binaries/gopls-0.25.0/gopls /usr/local/bin/
ENV PATH="/opt/servers/binaries:${PATH}"

# Only the C compiler: GCC bug 71626 crashes it before it assembles or links.
COPY --from=old_gcc /compilers/gcc/4.9.0/bin/gcc /opt/gcc-4.9.0/bin/gcc
COPY --from=old_gcc /compilers/gcc/4.9.0/lib/gcc /opt/gcc-4.9.0/lib/gcc
COPY --from=old_gcc /compilers/gcc/4.9.0/libexec /opt/gcc-4.9.0/libexec
RUN find /opt/gcc-4.9.0/libexec -name 'cc1plus' -delete \
  && ln -s /opt/gcc-4.9.0/bin/gcc /usr/local/bin/gcc-4.9.0

COPY demo /demo
COPY bench/macrobenchmarks/c/gcc-71626/r.sh bench/macrobenchmarks/c/gcc-71626/small.c /demo/gcc-71626/
COPY --from=perses /perses_deploy.jar /demo/perses_deploy.jar
RUN rm -f /demo/Dockerfile* /demo/build_image.sh
WORKDIR /demo
CMD ["bash"]
