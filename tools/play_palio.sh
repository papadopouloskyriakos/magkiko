#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# Build only the web emulator and serve its generated assets on loopback.
set -euo pipefail
cd "$(dirname "$0")/.."
if ! command -v emcc >/dev/null && [[ -x build/web-toolchain/install/emscripten/emcc ]]; then
    export PATH="$PWD/build/web-toolchain/install/emscripten:$PATH"
    export EM_CONFIG="$PWD/build/web-toolchain/emconfig"
fi
if command -v emcc >/dev/null; then
    python3 base/tools/build.py app --web
elif [[ ${1:-} == --build-only || ! -s app/build/emu/app.wasm || ! -s app/build/emu/index.html ]]; then
    echo "The browser build requires Emscripten on PATH." >&2
    exit 1
else
    echo "Using the existing app/build/emu browser build."
fi
if [[ ${1:-} == --build-only ]]; then exit 0; fi
port=${1:-8765}
echo "Open http://127.0.0.1:$port/ and choose Switch on, then PLAY."
exec python3 -m http.server "$port" --bind 127.0.0.1 --directory app/build/emu
