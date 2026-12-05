# Developing flux-engine

This document tells you how to build, test and release flux-engine. [`docs/add-a-ugen.md`](docs/add-a-ugen.md) follows one UGen from its source files to a note in Flux.

## Toolchain

This repository has no Nix dev shell. The scripts run in the toolchain image: `scripts/in-image.sh <command>` (needs podman) builds the image from the `Containerfile` and runs the command in it. The `Containerfile` is the record of the toolchain versions:

| Part | Version |
|---|---|
| Emscripten SDK | 4.0.21 |
| Rust | `nightly-2026-07-02` with `rust-src`, targets `wasm32-unknown-emscripten` and `wasm32-unknown-unknown`; stable 1.99.1 for the native build |
| wasm-bindgen-cli | 0.2.127 |
| Node.js | the one in the Emscripten SDK |
| Chromium (tests) | the one of `@playwright/test` 1.62.1 |
| SuperCollider, Faust | 3.14.1 and 2.85.9, from a pinned nixpkgs |

The scripts also run on a host that has the toolchain: SuperSonic's (CMake, a C++ compiler, Rust, the audio development libraries), Python 3.11 or later, and for the tests sclang, scsynth and numpy. The build folders of the image and of a host build are not compatible: use `--clean` on the build scripts when you change from one to the other.

### Just recipes

The `just` recipes are the same in all repositories of the Flux stack. Run `just --list` to see them all. The recipes need no dev shell.

| Recipe | What it runs in flux-engine |
|---|---|
| `just check` | The fast check: the native build and the native reference tests in the image |
| `just test` | The CI test job: `scripts/ci.sh` in the image |
| `just lint` | actionlint, then ruff (`ruff check` and `ruff format --check`, settings in `ruff.toml`) in the image. `just lint correct` fixes and formats first |
| `just build` | The native and the web build in the image |
| `just release <version>` | Makes the tag `v<version>` by hand, after it checks that `CHANGELOG.md` has a section for the version (see [Release](#release)) |

## Layout

| Path | Contents |
|---|---|
| `supersonic/` | SuperSonic, a submodule pinned to a release tag |
| `patches/supersonic-extra-plugins.patch` | Adds the `SCSYNTH_EXTRA_PLUGINS` hook to SuperSonic's engine build |
| `mi-UGens/` | [mi-UGens](https://github.com/v7b1/mi-UGens), a submodule pinned to a commit; the engine builds `MiPlaits` from it |
| `patches/mi-UGens/` | Patches that the build applies to `mi-UGens` |
| `ugens.toml` | The manifest: the UGens that the hook adds (the isospin release with its version and SHA-256, and third-party UGens from submodules) |
| `scripts/prepare.py` | Applies the patches, puts the UGen sources into `build/` and generates the hook input from `ugens.toml` (`build/plugins/extra-plugins.cmake` and `.h`: sources, build settings and load calls) |
| `scripts/build-native.sh` | Builds the native server into `build/native` |
| `scripts/build-web.sh` | Builds the web engine (wasm, client, workers) into `build/web/dist` |
| `scripts/package.py`, `engine-version.env` | Makes the engine package for Flux from the web build, and its version |
| `Containerfile`, `scripts/in-image.sh` | The toolchain image, and a command to run the scripts in it |
| `test/` | Tests of `prepare.py` (`test/test_prepare.py`) and of the built engine (`test/web`: the web engine in Chromium) |
| `scripts/ci.sh`, `.github/workflows/release.yml` | All builds and tests and the package in one script; the workflow runs it in the toolchain image and releases the package |
| `.github/actions/build-and-test` | Builds the toolchain image and runs `scripts/ci.sh` in it; the release and the tracking workflow use it |
| `scripts/track.py`, `.github/workflows/track.yml` | Look once a day for new SuperSonic and isospin releases, test one bump with all of them and open a pull request or an issue |

After a build, `git status` shows the `supersonic` and `mi-UGens` submodules as changed: `scripts/prepare.py` applied the patches to their working trees. This is correct.

## Add a UGen

Add an entry to `ugens.toml`. `scripts/prepare.py` generates the CMake source list, the declarations and the `<Name>_Load` calls from it; do not write UGen names into SuperSonic's files. A new isospin UGen needs no change here: release isospin and change the version and SHA-256 of the `[isospin]` entry.

A third-party UGen is a `[[sources]]` entry: a submodule (`root`), its source files (globs, relative to `root`), include folders, compile definitions, the load function (`load`; C++ linkage unless `linkage = "c"`), class files, patches and a licence `notice` for the package. `ugens.toml` has the `MiPlaits` entry as an example. A source file that two entries name is built once; it must then have the same build settings in both. Which UGens come in follows the UGen selection rule of the project wiki: one at a time, for what Flux needs; a UGen that needs a patch only on purpose.

The engine runs the constructors of the UGens on the audio thread. A UGen must not use the heap there (`new`, `malloc`); it must use `RTAlloc`. Each Plaits node takes about 43 KB of the real-time pool (8 MB by default).

The tests of `prepare.py` need no build, no network and no Faust:

```sh
python3 -m unittest discover -s test -p 'test_*.py'
```

## Build and test (native)

The first build downloads the isospin release into `build/downloads` and checks its SHA-256.

```sh
git submodule update --init --recursive
scripts/in-image.sh scripts/build-native.sh
scripts/in-image.sh test/native-woodbar.sh
```

`test/native-woodbar.sh` compares the headless SuperSonic with a render in native scsynth. It also needs sclang and scsynth 3.14.1 on `PATH` (the toolchain image has them from nixpkgs), and numpy for `python3` (else `uv`). It builds the isospin UGens as a plugin for native scsynth (`test/native-plugin`) and takes their classes from `build/isospin/classes`; it does not use the SuperCollider extensions of the machine. It also checks that the SynthDef that the class makes is the same as the fixture of the web tests (`test/assets/wb.scsyndef`).

`test/native-superpos.sh` does the same for the IsoSuperPos granular UGen of isospin, with a test buffer that `/b_gen` fills (the engine reads no files). It also renders the same cloud made of SuperCollider's own `Impulse`, `Phasor` and `GrainBuf` in native scsynth: IsoSuperPos must give the same output (`test/compare-superpos.py`). For IsoSuperPosLive it renders a sine input that changes from 440 to 880 Hz, once with the recording open and once frozen, and checks that the output follows the input or keeps it (`test/compare-superpos-live.py`). The SynthDefs are in `test/superpos-synthdefs.scd`; the web fixtures are `test/assets/sp.scsyndef` and `test/assets/sp_live.scsyndef`. `test/web/superpos-cpu.spec.mjs` is a measurement, not a test: with `SUPERPOS_CPU=1` it finds how many IsoSuperPos voices the web engine plays in real time at overlap 5, 20 and 60.

## Build and test (web)

```sh
scripts/in-image.sh scripts/build-web.sh
scripts/in-image.sh npm ci
scripts/in-image.sh test/make-battery.sh
scripts/in-image.sh npx playwright test -c test/web
```

On a host with the toolchain, run the same commands without `scripts/in-image.sh`, and first `npx playwright install chromium`.

The web build took about 2 minutes on a desktop machine (first build, empty caches). The tests play the woodbar test SynthDef (`test/assets/wb.scsyndef`, made by `test/make-synthdef.scd`) and the MiPlaits test SynthDef (`test/assets/plaits_test.scsyndef`, made by `test/make-plaits-synthdef.scd`; each of the 24 engines must sound, with no NaN and no `/fail`).

The **test battery** (`test/web/battery.spec.mjs`) covers every UGen of the package with no test code of its own. `test/make-battery.sh` (needs sclang, as the native test) writes one SynthDef for each class file in `build/classes`: the UGen with its default inputs. For each UGen the battery checks that the SynthDef loads and plays with no `/fail` and with finite output, and that the engine keeps real time with 16 nodes of it (the CPU budget). The web engine reports no CPU load, so the budget check counts the blocks that the engine processes in 2 s: at least 90 % of `sampleRate / 128` a second. The default inputs need not make a sound (`IsoWoodbar` strikes only on a gate); the specs of each UGen check the sound.

All web tests run in two modes:

- **SAB**: the page is cross-origin isolated (COOP and COEP headers) and SuperSonic uses shared memory.
- **postMessage**: the page has no such headers, the same as GitHub Pages, and SuperSonic uses postMessage.

In both modes the tests read the output with `AnalyserNode`s on the engine's output node. In SAB mode they also check SuperSonic's audio capture.

**Reproducible output.** The web build and the package give the same bytes from the same commit, in the toolchain image and on a host with the same toolchain versions, from any checkout path. `scripts/build-web.sh` keeps the build paths out of the output: cargo's `trim-paths` for Rust, and `-ffile-prefix-map` for C and C++ (the paths become `/flux-engine/…`, `/emsdk/…` and `/rustc/<commit>/…`). CMake reads these flags only when it configures a new build folder, so `build-web.sh` stops when the build folder was configured without them; run it once with `--clean`. The native build does not remove the paths.

**Size of the engine:** `clockwork-scsynth.wasm` is 2,939,901 bytes (2.9 MB; Release build, isospin 0.3.0, MiPlaits, SuperSonic 0.95.1, 2026-11-07). On SuperSonic 0.91.0 (2026-10-25) `scsynth-nrt.wasm` was 1,835,785 bytes, and 1,627,500 bytes without MiPlaits.

## Engine package

```sh
scripts/in-image.sh scripts/build-web.sh
scripts/in-image.sh scripts/package.py
```

The result is in `build/package`: the package folder `flux-engine-<version>/` (its contents are in the README), the tarball `flux-engine-<version>.tgz` and its `.sha256` (the same input gives the same bytes), and `latest`, a link to the last package folder.

A development build (isospin from `ISOSPIN_DIR`, or a working tree with changes) gets the suffix `-dev` and `kind=development` in `BUILDINFO`. Do not release it.

To use the package in Flux during development, set `FLUX_ENGINE_DIR` to the package folder when you start Flux's dev server (see Flux's `DEVELOPING.md`). `<flux-engine>` is the folder of this repository:

```sh
FLUX_ENGINE_DIR=<flux-engine>/build/package/latest pnpm dev
```

## Release

`.github/workflows/release.yml` makes the releases. It builds the toolchain image from the `Containerfile` (the GitHub Actions cache keeps its layers; the image is not published), runs `scripts/ci.sh` in it, and puts the tarball, its `.sha256` and the test log into a GitHub release. `scripts/ci.sh` does all the steps: the tests of `prepare.py`, the native build and the native reference test, the web build, the web tests with the battery, and the package.

**A merge to `main` that changes the version in `engine-version.env` releases.** When the tag `v<version>` does not exist, the workflow makes the release and the tag on the merged commit. When the tag exists, the run only builds and tests. A merge of a Track pull request releases in this way. To release a change of your own:

1. In the pull request of the change, or in a pull request after it, increase the version in `engine-version.env`. The version is `<SuperSonic version>-flux.<n>`: increase `<n>` by one.
2. In the same pull request, move the lines of `## [Unreleased]` in `CHANGELOG.md` to a new section `## [<version>] - <date>`, and add its link at the end of the file. A release stops when `CHANGELOG.md` has no section for its version.
3. Merge the pull request. The workflow builds, tests and releases.
4. In Flux, change the `flux-engine` URL in `package.json` to the new release and run `pnpm install`, so that `pnpm-lock.yaml` gets the hash of the new tarball. Flux CI then plays each Flux SynthDef in the new engine.

A push of the tag `v<version>` also releases, on that tag: `just release <version>` makes the tag after it checks the version, the working tree and the tags on `origin`. A run on a tag can use only the image caches of that tag and of `main`, and the cache keeps an entry only for 7 days after its last use. Thus run the workflow by hand on `main` first (Actions, Release, "Run workflow"; it builds and tests and makes no release), else the tag run builds the toolchain image from the start.

The workflow stops when the tag is not `v` plus the version in `engine-version.env`, when `CHANGELOG.md` has no section for the version, when `ISOSPIN_DIR` or `local.env` is set, or when the package is a development build. Run the same steps locally in a clean clone with:

```sh
scripts/in-image.sh scripts/ci.sh                          # no tag checks
scripts/in-image.sh scripts/ci.sh --release v0.91.0-flux.3 # with the tag checks
```

## New SuperSonic and isospin releases

`.github/workflows/track.yml` runs once a day. `scripts/track.py` puts all new releases into one bump, on a branch `track/<name>-<tag>` (for example `track/isospin-v0.5.0`), or `track/supersonic-<tag>+isospin-<tag>` when both have a new release:

- SuperSonic (a tag `vX.Y.Z`; no pre-releases): the submodule goes to the new tag.
- isospin: the `[isospin]` entry of `ugens.toml` gets the new version and SHA-256.
- `engine-version.env` gets one new version: `<X.Y.Z>-flux.1` for a new SuperSonic version, else the `flux.<n>` goes up by one.
- `CHANGELOG.md` gets a section for the new version, with the date of the run: the lines of `## [Unreleased]`, and one line for each bump first under "Changed" (for example `SuperSonic v0.102.0 → v0.103.1.`). The links at the end of the file change to match.

The workflow then builds and tests the bump the same as a release. When all passes, it opens a pull request; when not, an issue with the end of the test log. The text says whether the hook patch applies to the new SuperSonic, and shows a change of SuperSonic's toolchain pins (its `Dockerfile`), which the `Containerfile` must follow. The workflow never merges. The merge of the pull request releases the new engine version.

Each bump gets one pull request or issue. The workflow leaves out a bump that has one already, also a closed one: close it to skip those releases. A later release of one of the targets makes a new bump, which again has the skipped release. When a pull request is open and a second target gets a new release, the workflow opens a new pull request with both. Close the first one.

A manual run (Actions, Track, "Run workflow") can take a given SuperSonic tag instead of the newest, to try the workflow. The repository must allow GitHub Actions to create pull requests (Settings, Actions, General, "Allow GitHub Actions to create and approve pull requests"). `.tailor.yml` keeps this setting on (`can_approve_pull_request_reviews: true`).

To run `track.py` by hand (`scripts/track.py --body <file>` for all targets, or `scripts/track.py isospin --body <file>` for one), first run `git submodule update --init --recursive supersonic`. The script reads the SuperSonic version for `engine-version.env` from `supersonic/package.json` in the working tree, so a submodule that is not at its pin gives a wrong version.

A change that needs a new isospin release (for example tests of a new UGen) goes in this order: the isospin pull request, the isospin tag, the bump pull request here, and then the change. Until the bump is merged, `main` pins the old release, and the tests of the new UGen fail.

The tests of `track.py` are in `test/test_track.py` (no network and no git).

## Change a UGen locally

Set `ISOSPIN_DIR` to an isospin working copy, in the environment or in `local.env` (not in git). `<isospin>` is the folder of that working copy:

```sh
echo 'ISOSPIN_DIR=<isospin>' > local.env  # the environment has priority
scripts/in-image.sh scripts/build-native.sh
```

The build then makes the UGen sources from that working copy with isospin's `scripts/build-sc-static.py`, and compiles only the UGens that changed. This needs Faust and Python 3.11 or later. The toolchain image has both (Faust at the version of the isospin releases), and `scripts/in-image.sh` mounts the working copy read-only at the same path. An empty `ISOSPIN_DIR` in the environment turns `local.env` off. The build is a development build: the scripts print a warning, and `build/isospin/BUILDINFO` has `kind=development`. Do not release it. To ship a change, release isospin and change the `[isospin]` entry in `ugens.toml`.
