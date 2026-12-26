# Outlaws on MiSTer

Play the Gallery shooting range from CD 2, or play a sequence of firefights on all nine original story maps using both CDs. The combat campaign follows the disc order. Each encounter places four opponents near the original player start. Defeat them and press E or R3 to advance. The game saves the next chapter.

The source is in `TheForceEngine/TheForceEngine/TFE_Outlaws/Gallery` on [pinedra-outlaws](https://github.com/asturur/TheForceEngine/tree/pinedra-outlaws). The executable uses TFE’s polygon triangulator, a separate fixed-function OpenGL target and a 120 Hz gameplay simulation. The Dark Forces build stays independent.

**Scope** — The combat campaign uses new objectives. The original mission scripts, puzzle progression, cutscenes, music, inventory pickups, bosses and secondary fire remain unfinished. The map loader currently approximates slopes with flat planes and supports only part of the stacked geometry. Some actors and textures differ from the original. See [the development notes](outlaw.md).

## Play on the desktop

Install Git, Python 3.9+, CMake 3.18+, Ninja, a C++14 compiler, SDL2 development files with CMake support and desktop OpenGL with legacy fixed-function support.

```sh
git clone https://github.com/asturur/outlaws-mister.git
cd outlaws-mister
./scripts/setup.sh
python3 scripts/prepare.py "$HOME/Downloads/OUTLAWS_2.BIN" --disc1 "$HOME/Downloads/OUTLAWS_1.BIN"
./scripts/build.sh host
./build/host/outlaws-gallery game-data --campaign
```

Setup uses a pinned engine revision and leaves existing checkouts untouched. Run preparation again if you previously used the static viewer. The extractor reads the original MODE1/2352 CD 2 image directly or a directory containing the CD 2 versions of `OLGEO.LAB`, `OUTLAWS.LAB`, `OLTEX.LAB`, `OLOBJ.LAB`, `OLWEAP.LAB` and `OLSFX.LAB`. Omit `--disc1` for Gallery alone. Preparation writes 74 base files plus optional map resources in `game-data/story/` and refuses to replace conflicting files. Keep data, screenshots and SDK libraries local.

### Campaign and Gallery

Use `--campaign` to resume from `outlaws.progress` in the working directory. Completion of Ranch records COMPLETE and the next campaign starts from Hideout. Each chapter replenishes health and ammunition. Progress within a chapter is temporary. Use `--mission 1` through `--mission 9` to practice from that chapter without updating the checkpoint. Add `--paused` for a safe start, or `--weapon 2` to start with the rifle.

The green bar shows health. Enemies fire through open sightlines and move within their sectors in the campaign. Gallery gunmen stay in their stalls. A red border signals damage. The shotgun fires six pellets per shell. Press reload to load rounds in sequence. Shooting interrupts the reload if a round is available.

For Gallery, start without options to begin at the horse, or start at the middle lane with the following command.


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
| Select pistol, rifle or shotgun | 1, 2, 3 | D-pad left / right |
| Fire | Left click or F | Right trigger or right shoulder |
| Reload one round at a time | R | X |
| Toggle map | M | D-pad up |
| Use horse / advance after clearing a fight | E | Right stick click |
| Pause / resume | P | Start |
| Reset run | F5 | Y |
| Quit | Escape | Back |

Use `--fly` for the static viewer with E/Q or triggers for vertical movement and R or Start to reset the camera. Use `--map` to start gameplay with the map open.

## Check the build

```sh
python3 scripts/test.py
./build/host/outlaws-gallery game-data --inspect
./build/host/outlaws-gallery game-data --verify-route
./build/host/outlaws-gallery game-data --check
./build/host/outlaws-gallery game-data --capture build/entrance.ppm
./build/host/outlaws-gallery game-data --lane --capture build/range.ppm
```

With both discs prepared, `--inspect` tests all nine encounters headlessly. `--verify-route` runs the renderer and transitions in one process with a separate `outlaws.test-progress` file. The Gallery headless check walks from spawn to the center lane, tests the shutter, hits, reload and reset, then visits each trigger individually and verifies the bonus gate and horse exit. Expect 76 sectors, 426 walls, 274 triangles per floor or ceiling set, 19 world textures and 1,204 world triangles. For a free-camera capture use `--fly --camera X Y Z YAW PITCH`. Y points up and yaw zero faces positive Z. Both angles use degrees. Omit `--capture` to explore from that position.

## Build for Pinedra

The ARMv7 build uses the TFE Cortex-A9 toolchain. Tested with Zig 0.16.0 and Pinedra SDK 0.5.81. Set both paths to absolute locations.

```sh
export ZIG=/path/to/zig
export PINEDRA_SDK=/path/to/pinedra-sdk-0.5.81
./scripts/build.sh arm
python3 scripts/prepare.py "$HOME/Downloads/OUTLAWS_2.BIN" --disc1 "$HOME/Downloads/OUTLAWS_1.BIN" --out build/arm/game-data
```

For a private test on a configured Pinedra system, put `outlaws-gallery`, `lib/`, `run-hdmi.sh` and `game-data/` together in a dedicated directory. Run `sh run-hdmi.sh --check` to verify loading. Load the matching Pinedra SDK GPU core first for graphics, then run `sh run-hdmi.sh --campaign --paused` for 800 × 600 HDMI. The Gallery checks and nine-map route passed on MiSTer. Short 300-frame runs at the starting views measured 59.2 FPS in Hideout and 56.5 FPS in Town. Performance varies with the view.

This repository's scripts are licensed under GPL v2. The engine, SDK and original game data retain their respective licenses.
