#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ ${1:-arm} != arm ]]; then
    echo "Usage: $0 [arm]" >&2
    exit 2
fi
: "${ZIG:?Set ZIG to the full path of the Zig executable}"
: "${PINEDRA_SDK:?Set PINEDRA_SDK to the Pinedra SDK directory}"
[[ -x "$ZIG" && -f "$PINEDRA_SDK/lib/libGL.so" ]] || {
    echo "Check ZIG and PINEDRA_SDK paths." >&2
    exit 1
}
scripts/setup.sh
export ZIG_GLOBAL_CACHE_DIR="${ZIG_GLOBAL_CACHE_DIR:-$PWD/build/zig-cache}"
cmake -S TheForceEngine -B build/tfe -G Ninja -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_TOOLCHAIN_FILE="$PWD/TheForceEngine/port/armhf.cmake" \
    -DTFE_GPU_3D=ON -DTFE_OUTLAWS=ON -DENABLE_SYSMIDI=OFF -DPINEDRA_SDK="$PINEDRA_SDK"
cmake --build build/tfe --target tfe --parallel "${JOBS:-8}"
app=build/app
mkdir -p "$app/lib"
cp build/tfe/outlaws-mister scripts/run-hdmi.sh "$app/"
cp "$PINEDRA_SDK/core/Pinedra SDK.rbf" "$app/Outlaws.rbf"
cp "$PINEDRA_SDK/lib/"{libGL.so.1,libSDL2-2.0.so.0,libSDL2_image-2.0.so.0} "$app/lib/"
for dir in Captions Documentation ExternalData Fonts UI_Images UI_Text SoundFonts; do
    cp -R "TheForceEngine/TheForceEngine/$dir" "$app/"
done
cp TheForceEngine/port/licenses/COPYING* "$app/"
cp TheForceEngine/port/imgui/LICENSE.txt "$app/ImGui-LICENSE.txt"
cp LICENSE README.md "$app/"
cp scripts/Outlaws.md "$app/Documentation/markdown/TheForceEngine.md"
echo "Built $app/outlaws-mister. Supply game-data separately."
