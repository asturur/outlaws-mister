# Outlaws on MiSTer

An experimental viewer for the shooting gallery on the second Outlaws CD. You can fly from the canyon entrance to the target lanes using the original geometry, textures and palette tables. The viewer reads the player start from the map and adds 5.5 units for eye height.

The [viewer source](https://github.com/asturur/TheForceEngine/tree/dda9f1819c15f48b1a8d44d80a0ecd054bd978ea/TheForceEngine/TFE_Outlaws/Gallery) lives on the [pinedra-outlaws branch](https://github.com/asturur/TheForceEngine/tree/pinedra-outlaws). It uses TFE's polygon triangulator and a separate fixed-function OpenGL target. The regular Dark Forces build stays independent.

**Current scope** — Static floors, ceilings, walls, openings, grates and a sky panorama. Movement ignores collision. The viewer reads all 14 placements but only uses the player. There are no actors, scripted targets, working doors, combat or sound. Lighting, texture alignment and sky projection are provisional. See [the development notes](outlaw.md) for the other maps and the integration plan.

## View Gallery on the desktop

Install Git, Python 3.9+, CMake 3.18+, Ninja, a C++14 compiler, SDL2 development files with CMake support and desktop OpenGL with legacy fixed-function support.

```sh
git clone https://github.com/asturur/outlaws-mister.git
cd outlaws-mister
./scripts/setup.sh
python3 scripts/prepare.py "$HOME/Downloads/OUTLAWS_2.BIN"
./scripts/build.sh host
./build/host/outlaws-gallery game-data
```

Setup clones the engine at a pinned revision and leaves existing checkouts untouched. The extractor reads the original MODE1/2352 CD 2 image directly. You can also pass a directory containing the CD 2 versions of `OLGEO.LAB`, `OUTLAWS.LAB` and `OLTEX.LAB`. It writes 24 files under `game-data/` and refuses to replace conflicting files. No game files are included. Keep data, screenshots and SDK libraries local.

| Action | Keyboard | SDL controller connected at startup |
| --- | --- | --- |
| Move | W A S D | Left stick |
| Turn and look | Arrow keys | Right stick |
| Rise / descend | E / Q | Right / left trigger |
| Move faster | Hold left Shift | — |
| Reset to spawn | R | Start |
| Quit | Escape | Back |

## Check the viewer

```sh
python3 scripts/test.py
./build/host/outlaws-gallery game-data --check
./build/host/outlaws-gallery game-data --capture build/entrance.ppm
./build/host/outlaws-gallery game-data --camera -468 5.5 239 0 4 --capture build/range.ppm
```

The check runs without a window. Expect 76 sectors, 426 walls, 274 triangles per floor or ceiling set, 19 world textures and 1,204 world triangles. The camera accepts X, Y, Z, yaw and pitch. Y points up and yaw zero faces positive Z. Both angles use degrees. Omit `--capture` to explore from that position.

## Build for Pinedra

The ARMv7 build uses the TFE Cortex-A9 toolchain. Tested with Zig 0.16.0 and Pinedra SDK 0.5.81. Set both paths to absolute locations.

```sh
export ZIG=/path/to/zig
export PINEDRA_SDK=/path/to/pinedra-sdk-0.5.81
./scripts/build.sh arm
python3 scripts/prepare.py "$HOME/Downloads/OUTLAWS_2.BIN" --out build/arm/game-data
```

For a private test on a configured Pinedra system, put `outlaws-gallery`, `lib/`, `run-hdmi.sh` and `game-data/` together in a dedicated directory. Run `sh run-hdmi.sh --check` to verify loading, then `sh run-hdmi.sh` for 800 × 600 HDMI. The ARM loader and mesh passed under emulation. Display and controls still need verification on a board.

This repository's scripts are licensed under GPL v2. The engine, SDK and original game data retain their respective licenses.
