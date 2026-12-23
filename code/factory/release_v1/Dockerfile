# syntax=docker/dockerfile:1
# Toolchain image of the MTEval v1 small and medium tier (SIR programs, grep): the build image dc_sqlite without the
# SQLite build. dc_sqlite was built from the artifact's Code/mc/targets/sqlite/sqlite.dockerfile
# (github.com/nus-test/metamorphic_coverage @ 5d52863) by mc-validity's common/code/kit/build_images.sh, which replaces
# only the Mull apt repository (no longer served) with the identical Mull 0.34.2 package from GitHub, pinned by SHA-256.
#
#   gcc 11.4 (Ubuntu 22.04 build-essential) + gcovr 6.0   coverage builds
#   clang-15 / LLVM 15.0.7 + Mull 0.34.2 (mull-ir-frontend-15, mull-runner-15)   mutant builds and runs
#
# The last RUN fails the build if any of these versions differs, so an image that builds has the release toolchain.
# Reference platform of the release: linux/amd64. linux/arm64 builds too (Mull publishes the same version for it);
# see README.md "Rebuild check" for what was compared on arm64.
#
#   docker build -t mteval-dataset-builder -f code/factory/release_v1/Dockerfile code/factory/release_v1
FROM ubuntu:22.04@sha256:b000e69a50ff940390233025e7a337fb8469b509e2334fa4d018ac30f3e18cdb
ARG TARGETARCH
ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=Africa/Lusaka

# Same packages as the artifact's sqlite.dockerfile (minus tclsh, crudini, vim, which only the SQLite build uses)
RUN apt-get update && apt-get install -y --no-install-recommends \
        git build-essential python3 python3-pip curl ca-certificates clang-15 llvm-15 \
    && rm -rf /var/lib/apt/lists/*
# gcovr 6.0 as in the artifact; numpy for sir_pack.py (the evalpy step)
RUN pip3 install --no-cache-dir gcovr==6.0 iniparse==0.5 numpy==1.26.4

# Mull 0.34.2 for LLVM 15, the package build_images.sh installs (amd64 hash identical to its pin)
RUN set -eu; \
    REL=https://github.com/mull-project/mull/releases/download/0.34.2; \
    case "$TARGETARCH" in \
      amd64) DEB=Mull-15-0.34.2-LLVM-15.0.7-ubuntu-amd64-22.04.deb;   SHA=175fc9a299648c7813db027b2d4f6af31086af61f4db0dc4141f050f33371c30 ;; \
      arm64) DEB=Mull-15-0.34.2-LLVM-15.0.7-ubuntu-aarch64-22.04.deb; SHA=150e5901bc99c3755ef00acd4fd31681d3f38bac9d1fff83b922b7a60e7ca224 ;; \
      *) echo "unsupported platform $TARGETARCH" >&2; exit 1 ;; \
    esac; \
    curl -fsSL -o /tmp/mull.deb "$REL/$DEB"; \
    echo "$SHA  /tmp/mull.deb" | sha256sum -c -; \
    apt-get update && apt-get install -y /tmp/mull.deb && rm -rf /tmp/mull.deb /var/lib/apt/lists/*
RUN update-alternatives --install /usr/bin/mull-runner mull-runner /usr/bin/mull-runner-15 1

# Fail the build unless the toolchain is the one recorded in subject_meta.json (toolchain) of the v1 packages
RUN set -eu; \
    gcc --version | head -1 | grep -q ' 11\.4\.'; \
    gcovr --version | head -1 | grep -q 'gcovr 6\.0'; \
    clang-15 --version | head -1 | grep -q 'version 15\.0\.7'; \
    test -f /usr/lib/mull-ir-frontend-15; \
    mull-runner-15 --version 2>&1 | grep -q '0\.34\.2'; \
    { gcc --version | head -1; gcovr --version | head -1; clang-15 --version | head -1; mull-runner-15 --version 2>&1 | grep -i version | head -1; } \
      | tee /etc/mteval-toolchain.txt

COPY sir/ /opt/factory/sir/
COPY release/ /opt/factory/release/
ENV MULL_CFG=/opt/factory/sir/mull_all.yml
WORKDIR /w
CMD ["/bin/bash"]
