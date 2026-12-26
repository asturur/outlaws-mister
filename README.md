# Outlaws on MiSTer

This development port runs Outlaws in The Force Engine on MiSTer with Pinedra. The engine is the Dark Forces Pinedra branch with an Outlaws game module. The build uses the existing `tfe` target, Jedi sector renderer, Pinedra GPU backend, settings, input mapping, audio mixer and save system. The former standalone Gallery executable has been retired.

**Campaign status** — Gallery and all nine story levels load from your own CDs. The story follows OUTLAWS.RCS. It uses placed actors, pickups, original INF controllers, player damage, enemy fire and nine weapon slots. Named opponents drive the mission endings except for Train, which uses its scripted exit. The entire campaign has yet to be verified by playing it through.

Gunmen use directional walk, fire, hit and death sequences from the CD. Fallen gunmen remain on the ground. The status bar, cards, rifle scope, inventory art and message font come from your CDs. When upgrading, rerun the two-disc preparation command and copy the updated game-data folder with the new executable. Version 7 saves preserve hinged doors even while they swing. Versions 5 and 6 load with those doors closed. Version 5 also loads with the weapon idle. Older builds cannot load version 7 saves.

The bar uses its native 640-pixel width, centered at the bottom, with an optional 2x scale at 1280×720. Ammo sits on the left. Each Gatling card represents up to ten loaded rounds. Reserve cards disappear at zero. Each heart on the right represents up to ten health points. The middle gauge shows stamina and switches to air while submerged. The rifle sight magnifies only the view inside the lens.

Running uses stamina and gradually reduces the extra running speed. Walking and resting recover stamina. The air gauge is an estimate and drowning damage is still pending. Armor absorbs incoming gunfire one point at a time. James starts campaign missions with a lantern and 60 units of oil on a fresh start. The lantern consumes one unit per lit second, fades in and out, lights nearby surfaces through doorways and goes out underwater. The brightness curve and badge timing are provisional.

Gunfire leaves up to 64 wall marks per level. Smoke dissipates over six frames. Marks move with swinging doors and clear on reload. These effects use BULLETHL.NWX and SMOKE.NWX from the original discs. The lantern also needs IOIL.ITM and LIGHT.WAV. Rerun the preparation step when upgrading older data folders.

Remaining work includes underwater visuals and swimming physics, enemy movement and attack patterns, special boss behavior, drop timing, exact HUD spacing, some puzzle and switch behavior, and comparison of the movie timing and audio mix with the original. More detail is in [the engine notes](outlaw.md).

## Pinedra Collection

When using the Collection package, skip the standalone build. Clone this repository with Git and follow **Prepare your own CDs** below. Copy the complete `game-data` folder into the Collection install folder, keeping its name and subfolders. Choose **Outlaws** and install. The installer uses your copy of OLWON.PCX from OUTLAWS.LAB for the game picture. Keep the two original disc images on your computer.

## Build

Use Git, CMake, Ninja, Bash, Python 3.9 or later and the Pinedra ARM toolchain. The tested SDK is 0.5.81 with Zig 0.16.0. Use absolute paths. The setup script clones the pinedra-outlaws branch and checks the pinned engine revision.

```sh
git clone https://github.com/asturur/outlaws-mister.git
cd outlaws-mister
export ZIG=/path/to/zig
export PINEDRA_SDK=/path/to/pinedra-sdk-0.5.81
./scripts/build.sh arm
```

Setup uses git clone and checks the revision. An existing engine checkout at another revision is left alone. Build output goes in `build/app`.

## Prepare your own CDs

Use the two original raw BINs with their matching CUE files. The first command extracts the maps, scripts, items, graphics and sounds locally. It refuses to overwrite different resources. The second command needs FFmpeg and about 2.3 GiB for optional movie and music playback. The third runs converter and campaign data checks.

```sh
python3 scripts/prepare.py "$HOME/Downloads/OUTLAWS_2.BIN" --disc1 "$HOME/Downloads/OUTLAWS_1.BIN"
python3 scripts/media.py "$HOME/Downloads/OUTLAWS_1.BIN" "$HOME/Downloads/OUTLAWS_2.BIN"
python3 scripts/test.py
```

For Gallery only, omit `--disc1` and skip the media step. Keep all extracted data private and outside version control.

## Run on MiSTer

Copy the contents of `build/app` and the entire `game-data` folder into the same dedicated directory. Preserve the existing `user` folder when updating. Load the packaged Pinedra core `Outlaws.rbf`, then run `sh run-hdmi.sh` there. The launcher defaults to 800 × 600 HDMI. Game settings and TFE saves live under `user`.

- Start or Escape pauses the game. D-pad or arrows choose the mission and difficulty. Confirm with A or Enter. Select **Start selected mission** to apply the choice.
- Back or Alt+F1 opens TFE settings and saves. In the TFE menu the right stick moves the pointer and R3 clicks. Graphics settings use the Pinedra path for resolution, aspect, integer HUD scale, filtering, MSAA, mipmaps, lighting and bloom. Bilinear filtering also smooths the held weapon. HUD cards and text stay pixel sharp.
- Left stick moves and right stick looks. Use the right trigger to fire, left trigger for secondary fire and shoulders to cycle weapons. Right mouse also fires the secondary action. Reload with D-pad down, F4 or R. Tap for one revolver round or rifle cartridge, or hold to load more. Hold secondary fire to fan the revolver. A jumps, B runs, X crouches and Y or E interacts or restarts after death. Stand close and face the door panel to open it. Face the swung panel to close it. Iron, brass and steel keys work automatically when you use a matching lock. L3 uses a doctor bag if available. In water, crouch dives and jump swims upward.
- D-pad up or Tab opens the map. Use the map zoom bindings to change scale. D-pad left or F2 toggles the rifle scope after collecting it. D-pad right or F5 opens and closes inventory. With inventory open, cycle items using the shoulder buttons and press Y to select. Selecting a doctor bag uses it when hurt. Selecting the lantern toggles it if you have oil. L or F8 also toggles the lantern.
- Alt+F5 saves and Alt+F9 loads. Saves belong to this port and are versioned. The old prototype's progress files are incompatible.
- Launch with `--paused`, `--gallery`, or a level name such as `TRAIN`. The default difficulty is Bad. Choose `--good` or `--ugly` for the other settings. Use or jump skips a movie.

## Validation

Run `sh run-hdmi.sh --check` with both discs prepared and the Pinedra core loaded. Repeat with `--good` and `--ugly`. Inspect the log for ten **Tested** records ending with RANCH and no test failures. This mode exercises rendering, simulation, in-memory save restoration and scripted actions directly. Checks include gunman animation and corpse persistence, masked cover, the Hideout brass door, Town guestbook and shovel, Train paired doors and exit, Mill gear counter, Cliff lock, water transitions, key drops and the Ranch window. It does not walk every route or validate every encounter. Use `--movie-test` to test the Ranch clip and return to the game.

The wrapper scripts are GPL v2. The engine, SDK, original game files and media retain their respective licenses.
