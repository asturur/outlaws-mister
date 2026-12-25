# Outlaws on MiSTer

An experimental single-player shooting range built from the second Outlaws CD. You can walk from the canyon to the target lanes, step on plates, open shutters, shoot through the grates and return to the horse. Use `--lane` to start across from an open target.

The source is in `TheForceEngine/TheForceEngine/TFE_Outlaws/Gallery` on [pinedra-outlaws](https://github.com/asturur/TheForceEngine/tree/pinedra-outlaws). The executable uses TFE’s polygon triangulator, a separate fixed-function OpenGL target and a 120 Hz gameplay simulation. The Dark Forces build stays independent.

**Current scope** — This prototype implements the flat Gallery map, a subset of its INF actions, stationary targets, primary pistol fire and eight original sound effects. Target behavior, scoring, movement and weapon timing are provisional. There is no enemy AI, damage to the player, secondary fire, campaign, music or save system. See [the development notes](outlaw.md).

## Play on the desktop

Install Git, Python 3.9+, CMake 3.18+, Ninja, a C++14 compiler, SDL2 development files with CMake support and desktop OpenGL with legacy fixed-function support.

```sh
git clone https://github.com/asturur/outlaws-mister.git
cd outlaws-mister
./scripts/setup.sh
python3 scripts/prepare.py "$HOME/Downloads/OUTLAWS_2.BIN"
./scripts/build.sh host
./build/host/outlaws-gallery game-data
```

Setup uses a pinned engine revision and leaves existing checkouts untouched. Run preparation again if you previously used the static viewer. The extractor reads the original MODE1/2352 CD 2 image directly or a directory containing the CD 2 versions of `OLGEO.LAB`, `OUTLAWS.LAB`, `OLTEX.LAB`, `OLOBJ.LAB`, `OLWEAP.LAB` and `OLSFX.LAB`. It writes 64 files under `game-data/` and refuses to replace conflicting files. Keep data, screenshots and SDK libraries local.

### Quick start

```sh
./build/host/outlaws-gallery game-data --lane
```

Stand on the raised strip in front of a grate to start its light and shutter. The grate blocks movement but allows gunfire. The reticle flashes red on a hit. Each distinct target adds one mark on the right, even if it survives. The large rounds on the left show the loaded cylinder and the small marks show the reserve. Reload between lanes. After seven main shutters open, the northeast passage opens. Use the horse near the canyon start to end the run and print your score.

The map faces north. The arrow shows the player. Red targets turn green when hit. The blue marker is the horse. Use the map in the black corridors.

| Action | Keyboard / mouse | SDL controller connected at startup |
| --- | --- | --- |
| Move / aim | W A S D / mouse or arrows | Left / right stick |
| Run / crouch | Left Shift / C | Left shoulder / B |
| Jump | Space | A |
| Fire | Left click or F | Right trigger or right shoulder |
| Reload one round at a time | R | X |
| Toggle map | M | D-pad up |
| Use horse | E | Right stick click |
| Pause / resume | P | Start |
| Reset run | F5 | Y |
| Quit | Escape | Back |

Use `--fly` for the static viewer with E/Q or triggers for vertical movement and R or Start to reset the camera. Use `--map` to start gameplay with the map open.

## Check the build

```sh
python3 scripts/test.py
./build/host/outlaws-gallery game-data --check
./build/host/outlaws-gallery game-data --capture build/entrance.ppm
./build/host/outlaws-gallery game-data --lane --capture build/range.ppm
```

The headless check walks from spawn to the center lane, tests the shutter, hits, reload and reset, then visits each trigger individually and verifies the bonus gate and horse exit. Expect 76 sectors, 426 walls, 274 triangles per floor or ceiling set, 19 world textures and 1,204 world triangles. For a free-camera capture use `--fly --camera X Y Z YAW PITCH`. Y points up and yaw zero faces positive Z. Both angles use degrees. Omit `--capture` to explore from that position.

## Build for Pinedra

The ARMv7 build uses the TFE Cortex-A9 toolchain. Tested with Zig 0.16.0 and Pinedra SDK 0.5.81. Set both paths to absolute locations.

```sh
export ZIG=/path/to/zig
export PINEDRA_SDK=/path/to/pinedra-sdk-0.5.81
./scripts/build.sh arm
python3 scripts/prepare.py "$HOME/Downloads/OUTLAWS_2.BIN" --out build/arm/game-data
```

For a private test on a configured Pinedra system, put `outlaws-gallery`, `lib/`, `run-hdmi.sh` and `game-data/` together in a dedicated directory. Run `sh run-hdmi.sh --check` to verify loading, then `sh run-hdmi.sh` for 800 × 600 HDMI. Gameplay checks passed under ARMv7 emulation. HDMI, audio output, controls and performance still need verification on a board.

This repository's scripts are licensed under GPL v2. The engine, SDK and original game data retain their respective licenses.
