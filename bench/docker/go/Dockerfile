# Reduction image for macrobenchmarks/go.
#
# Every Go release a benchmark oracle needs is baked in at a pinned version, as a self-contained
# tree under /opt/go/<version>, and each r.sh names the two it wants.
#
# Build with ./build_image.sh (which is just `docker build` with the right context).

FROM ubuntu:22.04

# python3: run_benchmark.py runs *inside* this container.
RUN apt-get update \
  && apt-get install --yes --no-install-recommends \
    ca-certificates \
    curl \
    python3 \
  && rm -rf /var/lib/apt/lists/*

ENV GO_ROOT=/opt/go
COPY install_toolchain.sh /usr/local/bin/install_toolchain.sh

RUN install_toolchain.sh 1.13 68a2297eb099d1a76097905a2ce334e3155004ec08cdea85f24527be3c48e856
RUN install_toolchain.sh 1.15 2d75848ac606061efe52a8068d0e647b35ce487a15bb52272c427df485193602
RUN install_toolchain.sh 1.16 013a489ebb3e24ef3d915abe5b94c3286c070dfe0818d5bca8108f1d6e8440d2
RUN install_toolchain.sh 1.17 6bf89fc4f5ad763871cf7eac80a2d594492de7a818303283f1366a7f6a30372d
RUN install_toolchain.sh 1.18 e85278e98f57cdb150fe8409e6e5df5343ecb13cebf03a5d5ff12bd55a80264f
RUN install_toolchain.sh 1.19 464b6b66591f6cf055bc5df90a9750bf5fbc9d038722bb84a9d56a2bea974be6
RUN install_toolchain.sh 1.20 5a9ebcc65c1cce56e0d2dc616aff4c4cedcfbda8cc6f0288cc08cda3b18dcbf1
RUN install_toolchain.sh 1.21.0 d0398903a16ba2232b389fb31032ddf57cac34efda306a0eebac34f0965a0742
RUN install_toolchain.sh 1.22.0 f6c8a87aa03b92c4b0bf3d558e28ea03006eb29db78917daec5cfb6ec1046265
RUN install_toolchain.sh 1.23.0 905a297f19ead44780548933e0ff1a1b86e8327bb459e92f9c0012569f76f5e3
RUN install_toolchain.sh 1.24.0 dea9ca38a0b852a74e81c26134671af7c0fbe65d81b0dc1c5bfe22cf7d4c8858
RUN install_toolchain.sh 1.25.0 2852af0cb20a13139b3448992e69b868e50ed0f8a1e5940ee1de9e19a123b613

# Only for gopls, which calls the go command; the oracles name the releases they use.
ENV PATH="/opt/go/1.25.0/bin:${PATH}"
WORKDIR /tmp
