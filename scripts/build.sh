#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source_dir=TheForceEngine/TheForceEngine/TFE_Outlaws/Gallery
if [[ ! -f $source_dir/CMakeLists.txt ]]; then
    echo "Run scripts/setup.sh first." >&2
    exit 1
fi
target=${1:-host}
args=()
case "$target" in
    host) args+=(-DPINEDRA_SDK=) ;;
    arm)
        : "${ZIG:?Set ZIG to the full path of the Zig executable}"
        : "${PINEDRA_SDK:?Set PINEDRA_SDK to the full path of the SDK}"
        [[ -x "$ZIG" && -f "$PINEDRA_SDK/lib/libGL.so" ]] || {
            echo "Check ZIG and PINEDRA_SDK paths." >&2
            exit 1
        }
        export ZIG_GLOBAL_CACHE_DIR="${ZIG_GLOBAL_CACHE_DIR:-$PWD/build/zig-cache}"
        args+=("-DCMAKE_TOOLCHAIN_FILE=$PWD/TheForceEngine/port/armhf.cmake"
               "-DPINEDRA_SDK=$PINEDRA_SDK")
        ;;
    *) echo "Usage: $0 [host|arm]" >&2; exit 1 ;;
esac
out="build/$target"
cmake -S "$source_dir" -B "$out" -G Ninja -DCMAKE_BUILD_TYPE=Release "${args[@]}"
cmake --build "$out"
if [[ $target == arm ]]; then
    mkdir -p "$out/lib"
    cp "$PINEDRA_SDK/lib/libGL.so.1" "$PINEDRA_SDK/lib/libSDL2-2.0.so.0" "$out/lib/"
    cp scripts/run-hdmi.sh "$out/"
fi
