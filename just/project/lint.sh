#!/usr/bin/env bash
# ruff (check and format) on the Python scripts and tests, in the toolchain
# image. The argument `correct` also fixes and formats the code. `just lint`
# runs actionlint before this script. The settings are in ruff.toml.
set -euo pipefail
cd "$(dirname "$0")/../.."
if [ "${1:-check}" = correct ]; then
	scripts/in-image.sh sh -c 'ruff check --fix . && ruff format .'
fi
scripts/in-image.sh sh -c 'ruff check . && ruff format --check .'
