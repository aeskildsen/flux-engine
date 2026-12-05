# flux-engine

The [SuperSonic](https://github.com/samaaron/supersonic) engine (scsynth in the browser) with more UGens linked in, for [Flux](https://github.com/aeskildsen/flux).

SuperSonic links all UGens statically into the engine; it cannot load plugins at run time. This repository is an overlay: it keeps SuperSonic unchanged as a submodule, applies one small patch that lets a build add plugin sources, and builds the engine with its own UGens. The Faust UGens come as ready C++ sources from the releases of [isospin](https://github.com/aeskildsen/isospin); this repository runs no Faust.

## UGens

| UGen | Source |
|---|---|
| `IsoWoodbar` | `woodbar.dsp` in [isospin](https://github.com/aeskildsen/isospin) |
| `IsoPulsar` | hand-written C++ in [isospin](https://github.com/aeskildsen/isospin) (`native/pulsar/`) |
| `IsoSuperPos`, `IsoSuperPosLive` | hand-written C++ in [isospin](https://github.com/aeskildsen/isospin) (`native/superpos/`) |
| `MiPlaits` | [mi-UGens](https://github.com/v7b1/mi-UGens) (Mutable Instruments Plaits), with `patches/mi-UGens/miplaits-rt-alloc.patch` and `patches/mi-UGens/miplaits-plural-guest.patch`. Its first input is a MIDI note, not Hz. |

## Install

Each [GitHub release](https://github.com/aeskildsen/flux-engine/releases) has the engine package `flux-engine-<version>.tgz` and its `.sha256`. The version is `<SuperSonic version>-flux.<n>`. A package manager can install the tarball from its release URL. Flux uses pnpm:

```sh
pnpm add https://github.com/aeskildsen/flux-engine/releases/download/v<version>/flux-engine-<version>.tgz
```

## Use

The package has:

| Path | What it is |
|---|---|
| `dist/` | The web engine: client, workers, `wasm/clockwork-scsynth.wasm`. Give its URL to the SuperSonic client as `baseURL` and as `coreBaseURL`. |
| `supersonic.d.ts` | The TypeScript declarations of the SuperSonic client API. `package.json` names it in `types`, so that `import type { SuperSonic } from 'flux-engine'` types code against the engine in `dist/` |
| `classes/` | The SuperCollider class files of the UGens, for the sclang class path. With them, sclang compiles SynthDefs that use the UGens. |
| `BUILDINFO`, `LICENSE`, `NOTICE.md` | The kind of build and the source commits, the licence, and where the corresponding source is |
| `package.json` | The name and the version |

Serve `dist/` from the same origin as your page. The engine works with and without cross-origin isolation (COOP and COEP headers): with them, SuperSonic uses shared memory; without them, postMessage.

## Documentation

- [`docs/add-a-ugen.md`](docs/add-a-ugen.md): how a UGen gets into the engine and into Flux, with a checklist for the next one
- [`CHANGELOG.md`](CHANGELOG.md): the changes in each release
- [`DEVELOPING.md`](DEVELOPING.md): the toolchain, the `just` recipes, the build, the tests, the release, and the workflow that tracks SuperSonic and isospin releases

## Licence

AGPL-3.0-or-later, the same as SuperSonic. See `LICENSE`. The isospin UGen sources have their own licence notice (`build/isospin/NOTICE.md`). The third-party UGens keep their licences (GPL-3.0-or-later and MIT for `mi-UGens`); the `NOTICE.md` of the package lists them.
