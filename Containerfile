# The flux-engine toolchain image: everything that scripts/build-native.sh,
# scripts/build-web.sh and the web tests (test/web) need. This file is the
# record of the toolchain versions and the normal place to run the scripts.
# A host with the same versions also works; the image is the reference.
#
# Build and use it with scripts/in-image.sh (podman). A release build takes
# the UGen sources from the isospin release, and needs no Faust. Faust is in
# the image for development builds from an isospin working copy
# (ISOSPIN_DIR, see scripts/prepare.py).

# SuperCollider 3.14.1 for the native reference test (test/native-woodbar.sh),
# Faust 2.85.9 for ISOSPIN_DIR builds and ruff 0.16.10 for just lint, from
# nixpkgs at a pinned commit.
# The Nix image builds them (from the binary cache) and gives the packages
# with their dependencies (their closure) to the image below; the image needs
# no Nix. The commit is the one that also gives the Faust version of the
# isospin releases, so a development build uses the same Faust as a release.
FROM docker.io/nixos/nix:2.31.5@sha256:a0aa04d262a7682c5ff57438784808f2779de5413476417d2850e02f940464de AS nixpkgs
RUN nix --extra-experimental-features 'nix-command flakes' build \
      --out-link /supercollider \
      github:NixOS/nixpkgs/7fd4004d0511991fff3a0524856a9be09e28c5f0#supercollider \
 && nix --extra-experimental-features 'nix-command flakes' build \
      --out-link /faust \
      github:NixOS/nixpkgs/7fd4004d0511991fff3a0524856a9be09e28c5f0#faust \
 && nix --extra-experimental-features 'nix-command flakes' build \
      --out-link /ruff \
      github:NixOS/nixpkgs/7fd4004d0511991fff3a0524856a9be09e28c5f0#ruff \
 && mkdir -p /out/nix/store /out/opt \
 && cp -a $(nix-store --query --requisites /supercollider /faust /ruff) /out/nix/store/ \
 && ln -s "$(readlink /supercollider)" /out/opt/supercollider \
 && ln -s "$(readlink /faust)" /out/opt/faust \
 && ln -s "$(readlink /ruff)" /out/opt/ruff

# Ubuntu 24.04 (noble), amd64, pinned by digest.
FROM docker.io/library/ubuntu:24.04@sha256:a2d43bffc46670d7108bb3c0468c67c5557c4c92e83e1e34cbff1322ad1b94dc

ARG DEBIAN_FRONTEND=noninteractive

# Native build: the C++ toolchain, CMake (SuperSonic needs 3.24 or later) and
# the audio development libraries. git applies the patches. python3 runs
# scripts/prepare.py (it downloads the isospin release) and emsdk; xz-utils is
# for emsdk. curl installs Rust.
RUN apt-get update && apt-get install -y --no-install-recommends \
      build-essential cmake ninja-build pkg-config \
      libasound2-dev libudev-dev libjack-jackd2-dev libpipewire-0.3-dev \
      git curl ca-certificates python3 xz-utils bzip2 \
 && rm -rf /var/lib/apt/lists/*

# Emscripten SDK 4.0.21 (the version in SuperSonic's Dockerfile). emsdk also
# installs its own Node.js; the image uses it for the JavaScript bundle and
# the tests.
ENV EMSDK=/opt/emsdk
RUN git clone https://github.com/emscripten-core/emsdk.git "$EMSDK" \
 && git -C "$EMSDK" checkout --quiet b2436aafa7351ee1b581f15841f1b45ed716a279 \
 && "$EMSDK/emsdk" install 4.0.21 \
 && "$EMSDK/emsdk" activate 4.0.21 \
 && ln -s "$(ls -d "$EMSDK"/node/*/bin)" "$EMSDK/node/bin" \
 && rm -rf "$EMSDK/downloads"
ENV PATH=$EMSDK:$EMSDK/upstream/emscripten:$EMSDK/node/bin:$PATH

# Rust for clockwork: a stable toolchain for the native build; for the web
# build the nightly with rust-src (std is built again with atomics for the
# shared heap), the two wasm targets, and wasm-bindgen-cli at the version
# that clockwork/rust/Cargo.lock pins.
ENV RUSTUP_HOME=/usr/local/rustup CARGO_HOME=/usr/local/cargo
ENV PATH=$CARGO_HOME/bin:$PATH
RUN curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs \
      | sh -s -- -y --profile minimal --default-toolchain 1.99.1 \
 && rustup toolchain install nightly-2026-07-02 --profile minimal \
      --component rust-src \
      --target wasm32-unknown-emscripten --target wasm32-unknown-unknown \
 && cargo install wasm-bindgen-cli --version 0.2.127 --locked \
 && rm -rf "$CARGO_HOME/registry"

# Chromium for the web tests, at the version that @playwright/test 1.62.1
# (package.json) expects, with its system libraries.
ENV PLAYWRIGHT_BROWSERS_PATH=/opt/ms-playwright
RUN npx --yes playwright@1.62.1 install --with-deps chromium \
 && rm -rf /var/lib/apt/lists/* /root/.npm

# SuperCollider, Faust and ruff (see the first stage), and numpy for
# test/compare-renders.py. sclang uses QtWebEngine, which stops when it runs
# as root with its sandbox; the image runs as root.
COPY --from=nixpkgs /out/ /
ENV PATH=/opt/supercollider/bin:/opt/faust/bin:/opt/ruff/bin:$PATH QTWEBENGINE_DISABLE_SANDBOX=1
RUN apt-get update && apt-get install -y --no-install-recommends python3-numpy \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /work
