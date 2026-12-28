# Changelog

All important changes to flux-engine are in this file. The format is from [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). The version is `<SuperSonic version>-flux.<n>` (see `DEVELOPING.md`): a new SuperSonic version starts at `flux.1`, and each other release increases `<n>` by one. A pull request that changes the version moves the lines of `[Unreleased]` to the section of the new version. The Track workflow writes the lines of its bumps.

## [Unreleased]

## [0.107.2-flux.1] - 2026-12-28

### Changed

- SuperSonic v0.107.1 → v0.107.2.

## [0.107.1-flux.1] - 2026-12-25

### Changed

- SuperSonic v0.107.0 → v0.107.1.

## [0.107.0-flux.1] - 2026-12-23

### Changed

- SuperSonic v0.106.3 → v0.107.0.

## [0.106.3-flux.1] - 2026-12-18

### Changed

- SuperSonic v0.106.2 → v0.106.3.

## [0.106.2-flux.1] - 2026-12-16

### Changed

- SuperSonic v0.106.0 → v0.106.2.

### Fixed

- The `supersonic` submodule is at v0.106.0 again. A change to the Track workflow had set it back to v0.103.1, which made the package step stop on the version check.

## [0.106.0-flux.1] - 2026-12-10

### Changed

- SuperSonic v0.103.1 → v0.106.0.
- `just lint` also runs ruff on the Python scripts and tests, in the toolchain image. The image has ruff 0.16.10.
- The README is for users. Build, tests and release are in `DEVELOPING.md`.
- The Track workflow writes the changelog lines of a bump to `CHANGELOG.md`, and a release stops when `CHANGELOG.md` has no section for its version.

## [0.103.1-flux.1] - 2026-12-04

### Changed

- SuperSonic v0.102.0 → v0.103.1.
- The hook patch calls the extra plugins after `loadStaticPlugins()`, which SuperSonic now uses to load its own plugins.

## [0.102.0-flux.1] - 2026-12-04

### Changed

- SuperSonic v0.99.0 → v0.102.0.

## [0.99.0-flux.2] - 2026-11-21

### Added

- `IsoPulsar`, a pulsar synthesis UGen (isospin v0.6.0).

### Changed

- isospin v0.5.0 → v0.7.0.
- **Breaking:** each isospin class has the prefix `Iso`: `PhysWoodbar` is now `IsoWoodbar`, `SuperPos` is `IsoSuperPos` and `SuperPosLive` is `IsoSuperPosLive`. The arguments did not change. SynthDefs must use the new names.

## [0.99.0-flux.1] - 2026-11-18

### Changed

- SuperSonic v0.97.0 → v0.99.0 and isospin v0.4.0 → v0.5.0.
- A merge to `main` that changes the version in `engine-version.env` makes the release.
- The Track workflow puts all new releases of SuperSonic and isospin into one bump and one pull request.

## [0.97.0-flux.2] - 2026-11-16

### Added

- `SuperPos` and `SuperPosLive`, granular UGens (isospin v0.4.0), with native reference tests and web tests.

### Changed

- SuperSonic v0.95.1 → v0.97.0.
- The toolchain image is the build environment for all scripts. The repository has Tailor's settings and the shared `just` recipes.

## [0.95.1-flux.1] - 2026-11-07

### Changed

- SuperSonic v0.94.0 → v0.95.1 and isospin v0.2.0 → v0.3.0. The isospin UGens use the plugin API of SuperSonic, which can have more than one World (plural guest).

## [0.94.0-flux.2] - 2026-11-04

### Added

- The package has `supersonic.d.ts`, and `package.json` names it in `types`.

## [0.94.0-flux.1] - 2026-11-04

### Changed

- SuperSonic v0.92.0 → v0.94.0.

## [0.92.0-flux.1] - 2026-10-29

### Added

- The Track workflow: once a day it looks for a new SuperSonic release, tests the bump and opens a pull request or an issue.

### Changed

- SuperSonic v0.91.0 → v0.92.0.

## [0.91.0-flux.3] - 2026-10-26

### Added

- The release workflow: it builds, tests and releases the package on a version tag.
- The test battery: each UGen of the package loads and plays, with finite output, in real time.

## [0.91.0-flux.2] - 2026-10-25

### Added

- `MiPlaits` from mi-UGens, the first third-party UGen.
- `ugens.toml`: the manifest of the UGens that the build adds.

### Changed

- The native reference test runs in the toolchain image, which has SuperCollider.

## [0.91.0-flux.1] - 2026-10-24

### Added

- The first engine package: SuperSonic v0.91.0 with the isospin UGen `PhysWoodbar` (isospin v0.2.0), and the SuperCollider class files for sclang.

[Unreleased]: https://github.com/aeskildsen/flux-engine/compare/v0.107.2-flux.1...HEAD
[0.107.2-flux.1]: https://github.com/aeskildsen/flux-engine/compare/v0.107.1-flux.1...v0.107.2-flux.1
[0.107.1-flux.1]: https://github.com/aeskildsen/flux-engine/compare/v0.107.0-flux.1...v0.107.1-flux.1
[0.107.0-flux.1]: https://github.com/aeskildsen/flux-engine/compare/v0.106.3-flux.1...v0.107.0-flux.1
[0.106.3-flux.1]: https://github.com/aeskildsen/flux-engine/compare/v0.106.2-flux.1...v0.106.3-flux.1
[0.106.2-flux.1]: https://github.com/aeskildsen/flux-engine/compare/v0.106.0-flux.1...v0.106.2-flux.1
[0.106.0-flux.1]: https://github.com/aeskildsen/flux-engine/compare/v0.103.1-flux.1...v0.106.0-flux.1
[0.103.1-flux.1]: https://github.com/aeskildsen/flux-engine/compare/v0.102.0-flux.1...v0.103.1-flux.1
[0.102.0-flux.1]: https://github.com/aeskildsen/flux-engine/compare/v0.99.0-flux.2...v0.102.0-flux.1
[0.99.0-flux.2]: https://github.com/aeskildsen/flux-engine/compare/v0.99.0-flux.1...v0.99.0-flux.2
[0.99.0-flux.1]: https://github.com/aeskildsen/flux-engine/compare/v0.97.0-flux.2...v0.99.0-flux.1
[0.97.0-flux.2]: https://github.com/aeskildsen/flux-engine/compare/v0.95.1-flux.1...v0.97.0-flux.2
[0.95.1-flux.1]: https://github.com/aeskildsen/flux-engine/compare/v0.94.0-flux.2...v0.95.1-flux.1
[0.94.0-flux.2]: https://github.com/aeskildsen/flux-engine/compare/v0.94.0-flux.1...v0.94.0-flux.2
[0.94.0-flux.1]: https://github.com/aeskildsen/flux-engine/compare/v0.92.0-flux.1...v0.94.0-flux.1
[0.92.0-flux.1]: https://github.com/aeskildsen/flux-engine/compare/v0.91.0-flux.3...v0.92.0-flux.1
[0.91.0-flux.3]: https://github.com/aeskildsen/flux-engine/compare/v0.91.0-flux.2...v0.91.0-flux.3
[0.91.0-flux.2]: https://github.com/aeskildsen/flux-engine/compare/v0.91.0-flux.1...v0.91.0-flux.2
[0.91.0-flux.1]: https://github.com/aeskildsen/flux-engine/releases/tag/v0.91.0-flux.1
