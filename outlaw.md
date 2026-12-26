# Outlaws support in The Force Engine on MiSTer

## Combat campaign status

Use [the updated controls and tests](README.md) with the revision pinned in `scripts/setup.sh`. The prototype reads the nine RCS entries in order and prepares per-map LVT, OBT, PCX, palettes and colormaps from both discs. It uses the first texture of each ATX instruction list. Four texture aliases are best-effort matches. Z.PCX in Mill and RWRDROC01.PCX in Ranch fall back to DEFAULT.PCX. Verify them against original footage. The renderer uses alternate adjoins to recover split openings, chooses the closest floor for travel, and clips the visible sector set using horizontal and vertical portal intervals. Slopes, vertical links and general animated geometry need further work.

Current gameplay uses four gunmen around the player start. The roster prefers reachable authored positions with unobstructed sightlines and fills vacancies in the start sector. These are custom combat encounters. The story INF scripts, authentic mission completion and boss logic remain future work. The chapter checkpoint stores a mission name and refreshes the loadout on entry. The first valid start with a matching sector is used for ordinary levels. For Miner the invalid sector-zero start is skipped.

Every eighth 120 Hz tick, gunmen test sight through open portals. They approach, strafe in their sector, recoil on hits, aim and shoot. The range stalls keep their gunmen stationary. Cover, movement, distance and crouch affect incoming fire. Enemy movement, hit chances, damage, firing intervals and the starting shotgun ammunition are provisional. The weapons use separate loaded and reserve counts. IRIFLE and ISGUN give capacity, range, pellet count, spread and damage. IJ asset banks provide the first-person frames. The tests cover protected and exposed player positions, lethal damage, restart, switching, reload, all nine firefights and chapter transitions.

MiSTer passed the headless checks and the rendered route on the Pinedra SDK core. At 800 × 600 HDMI, two 300-frame starting views measured 59.16 FPS on Hideout and 56.48 FPS on Town after portal culling. These are short scene samples. Validate moving viewpoints, controller mappings and audible output separately.

## Gallery gameplay status

The [build and test instructions](README.md) cover the standalone Gallery prototype in `TFE_Outlaws/Gallery` on the engine’s `pinedra-outlaws` branch. The engine revision is pinned by `scripts/setup.sh`. This still bypasses TFE’s runtime LAB reader and game selection. The baseline descriptions below refer to the original Dark Forces checkout.

The player and weapon profile comes from CD 2 AIR.PHY, PLAYER.ITM, CIDJAMES.ITM and IPISTOL.ITM. The map supplies gravity, portal flags and stable sector and wall IDs. The new reader uses the first idle pose for each placed NWX sprite and selected IJPISTOL frames. Vertical NWX columns in these sprites store the bottom pixel first. The host extractor now reads OLOBJ, OLWEAP and OLSFX alongside the three original viewer archives.

Gallery’s 12 one-shot line triggers each control a light, shutter and pressure plate. The CRITTERS ceiling consumes NEXT_STOP events from the first nine lanes. Its seventh advance opens the passage. The FLICKER and FLICK2 sectors share a light cycle. The horse interaction uses HORSEND’s radius and ends the session. This is a Gallery-specific subset of INF behavior. General message routing, event masks, timing and collision with moving actors remain open.

`--check` exercises the continuous route from spawn to the center lane, grate collision, two shots on BGY5, cartridge accounting, reset, every trigger and the horse exit. This passes on the host and under ARMv7 emulation. See the hardware notes above for subsequent tests. Compare against original gameplay before treating run speed, crouch, weapon cadence, static target poses or the distinct-target score as accurate. The primary shot uses an instantaneous ray through open sectors and a sprite opacity test. The newer combat work above extends this original Gallery baseline.

Drover revision 597de72e supplied terminology and resource references for this work. The readers, movement, collision, shot handling, sound mixer and triggers were implemented independently against the supplied CD data.

## Decision and first milestone

Aim for **one original PC single-player mission running from the player's own data**. The first useful demonstration is a walk through a real location, across a sloped floor and through a working door. Call it a playable mission only after combat, objectives, save/load and the exit work. A map viewer is a separate milestone.

Keep the existing Dark Forces release intact. Use TFE's game interface and our Pinedra backend. Keep Outlaws-specific loading, rules and UI in `TFE_Outlaws`. Extend shared Jedi code where the same physical question needs one answer for rendering, movement and shooting.

**First rendering target → GALLERY on CD 2.** Its level geometry is flat and its directly named textures fit the current Pinedra constraints. Then use SHOOT for slopes and HIDEOUT for campaign work. For integration, fix the LAB reader, add a title-aware boot path and test one synthetic room.

The supplied 2.0 disc images have been inspected read-only. [Disc findings](#verified-on-the-supplied-20-cds) and the [mission table](#campaign-and-test-maps) describe the files. Gameplay, timing, memory and rendering on MiSTer remain unverified for Outlaws. Commands marked as proposals are not implemented.

### Navigation

[Verified format dictionary](#format-reference-checked-against-the-cds) · [LVB fields and flag masks](#geometry-field-dictionary) · [PCX padding](#palette-lookup-and-padded-textures) · [NWX and LAF](#nwx-and-laf-layouts)

| To investigate | Go to |
|---|---|
| Entry point, data directories, archive safety | [Boot](#1-boot-and-ownership) · [Data contract](#2-establish-the-data-contract) |
| World geometry, file formats, GPU changes | [Level data](#3-level-data-slopes-and-stacked-rooms) · [Assets and presentation](#4-asset-decoding-and-presentation) |
| Mission behavior, player and enemy rules | [Scripts](#5-scripted-world-and-mission-state) · [Movement and combat](#6-movement-combat-and-actors) |
| Media, progression and persistence | [Sound and films](#7-sound-films-and-campaign-flow) · [Saves](#8-saves-and-rollback) |
| Planning a development session | [Milestones](#9-milestones-and-acceptance-criteria) · [First session](#first-development-session) · [Open questions](#10-questions-to-resolve-in-the-first-running-build) |

## Evidence and boundaries

| Reference | What we can rely on | What still needs proof |
|---|---|---|
| [Our TFE fork at 3b63814d](https://github.com/asturur/TheForceEngine/tree/3b63814d9a99d3ef2189f7af16239aff0eecf478) and [standalone port at 3c6cdf0](https://github.com/asturur/darkforces-mister/tree/3c6cdf02aeb6c3744b0873039397938a5b7bd104) | Actual source and build inputs inspected for this document. The lamp fix is included. | Which DF assumptions can be removed without slowing DF down. |
| [Upstream status](https://theforceengine.github.io/Documentation.html), [roadmap](https://theforceengine.github.io/Roadmap.html), [master at 38d3d785](https://github.com/TheForceEngine/TheForceEngine/tree/38d3d78566ef6655a99e10bc3a98fb396a842f6b) | Outlaws is planned. The game entry point still returns failure. | Recheck when work resumes. A branch name or roadmap date is insufficient evidence of playability. |
| [TFE outlaws at 6eb608f6](https://github.com/TheForceEngine/TheForceEngine/tree/6eb608f67ba0e0f302a2fcf030c6e66d7f3ff465) and [vadjoin at 43d28660](https://github.com/TheForceEngine/TheForceEngine/commit/43d2866003334eb3bc68ec6c022cc2fc933ddf0b) | Candidate slope math, editor work and an older portal experiment. | Evaluate the changes separately. Neither establishes working Outlaws gameplay or portal clipping. |
| [Drover feature report](https://github.com/cckrause/drover-engine/blob/c3c89173cfe6772500e268d30b8f57cb4017a59f/README.md), [known gaps](https://github.com/cckrause/drover-engine/issues/13), [save failure case](https://github.com/cckrause/drover-engine/issues/6) | Independent evidence of feature scope and useful tests. Its author reports campaign startup, software rendering, actors, scripts, audio, saves and network play. | At this revision the author has chosen no license. No Drover code, implementation design, tests or data should be incorporated into this port on that basis. |
| [OutlawsX](https://github.com/Zbyl/OutlawsX/tree/8f8a74ea2b4681f23c6705507334c09a481f75c9) and [format notes](https://github.com/Zbyl/OutlawsX/blob/8f8a74ea2b4681f23c6705507334c09a481f75c9/OutlawsHlpFiles/README.md) | MIT project with third-party exceptions. Useful written format hypotheses and an independent geometry viewer. | Its parsers do not establish original runtime semantics. Verify ambiguous fields against actual files and behavior. Check individual licenses before importing anything. |
| [LucasArts demo controls, PDF pages 62–63](https://www.mocagh.org/lucasfilm/lucasartsarchives3-manual.pdf#page=62) | Published control and weapon behavior, including the demo's limited single-player inventory. | Confirm against the chosen retail build. Do not equate demo, retail, expansion and remaster data. |

Use Drover as a **file format reference**. Record field meanings in our own words, cross-check them against the player's files and write TFE readers independently. Keep archive facts separate from behavior inferred from another engine. Use the original game to verify behavior. Retain the source revision and confidence with each finding. Keep Drover code, tests and dependencies out of the port. Treat network play, remaster archives, a level editor, original save compatibility and expansion campaigns as later work.

**Path convention.** Engine paths below start in [the engine source directory](https://github.com/asturur/TheForceEngine/tree/3b63814d9a99d3ef2189f7af16239aff0eecf478/TheForceEngine), locally `TheForceEngine/TheForceEngine/`. Baseline paths starting with `port/` or `scripts/` are relative to [darkforces-mister](https://github.com/asturur/darkforces-mister/tree/3c6cdf02aeb6c3744b0873039397938a5b7bd104). DF means Dark Forces. A sector is a bounded region of the level. An adjoin connects it to another sector. A mirror here means the matching wall on the other side.

## 1. Boot and ownership

The [Outlaws entry point](https://github.com/asturur/TheForceEngine/blob/3b63814d9a99d3ef2189f7af16239aff0eecf478/TheForceEngine/TFE_Outlaws/outlawsMain.cpp) and LAB reader are compiled into our current GPU build. Selecting a game in a settings file alone cannot launch it.

| Inspect in this order | Present behavior | Proposed change and check |
|---|---|---|
| `TFE_Settings/gameSourceData.h`, `TFE_Settings/settings.cpp`, `TFE_FileSystem/paths-posix.cpp` | `Game_Outlaws`, names, paths and `OUTLAWS.LAB` exist. Defaults still favor DF. | Select one title before resolving paths. Keep game ID, name, source header, document root and save root consistent. Test two installations side by side. |
| `main.cpp` around 528, 597–624 and the command-line parser | Pinedra overrides startup after argument parsing, assigns the DF source header, and `validatePath()` checks `DARK.GOB` with a DF file-count threshold. | Add an explicit development selector such as `--game outlaws` and a title-aware validator. Retain the DF default. Honor `TFE_GAME_DATA` and `TFE_DATA_HOME`. A missing archive must name the file and title. |
| `TFE_Game/igame.cpp`, `TFE_Game/igame.h`, `TFE_Outlaws/outlawsMain.{h,cpp}` | `createGame()` already constructs Outlaws. Its startup fails, pause/audio/exit are empty and inherited save methods report failure. | Implement initial mount, direct mission start, failure cleanup, pause, resume, exit and level identity. Add saves when state is defined. Update the header for each override. Re-enter a level twice in one process. |
| `main.cpp` around 1035, `TFE_Jedi/Task/`, `TFE_DarkForces/darkForcesMain.cpp` | Main updates saves, calls the game loop and runs Jedi tasks. DF manages its own task setup. | Choose one owner for simulation ticks. Use a game session task or a loop hook, never advance simulation in both. Initialize task state on a new session and stop owned tasks before freeing level memory. |
| `TFE_FrontEndUI/frontEndUi.cpp`, `main.cpp`, `port/Gpu3D.cpp` | The picker mentions `DARK.GOB`. Menu pointer and `drawingWorld()` query `TFE_DarkForces::hasMenuCursor()`. | Ask the active game who owns input and whether the world, an overlay or a menu should be displayed. Test pause during play, returning from settings and leaving a mission. |
| `port/run-game.sh`, `port/package-game.sh`, Collection's `ports/darkforces/` | Standalone and Collection launchers validate DF files and select DF paths. | Use a distinct Outlaws launch entry, package ID, data directory and profile. For development launch the test binary directly. Leave DF launchers and pins alone. |

On load, release a partially mounted archive set on every failure. On exit, stop callbacks referencing level data, release objects and cached GPU handles, then unmount archives. Keep persistent settings independent of each level. The existing `TFE_Outlaws/CMakeLists.txt` globs local C++ files. Reconfigure after adding them and register any new subdirectories explicitly.

## 2. Establish the data contract

### Verified on the supplied 2.0 CDs

These are **static findings from OUTLAWS_1 and OUTLAWS_2**, not a claim about every edition. Both BINs were opened read-only. The CUE sheets identify track 1 as MODE1/2352. ISO 9660 sector `n` begins at byte `2352 × n + 16` and supplies 2,048 data bytes. The two primary volumes report 168,569 and 128,781 logical sectors. Read directory extents within the volume bounds. The sheets also list seven and eight audio tracks respectively. No CD audio was extracted or played. Retain the CUE sheets with their original images for any future media work.

The root README identifies version 2.0. The base `OL.VER` reports `1.1.1 Build 2` and the copy in `OLPATCH2.LAB` reports `2.0 MD, COMBO`. This is a useful check for patch selection. Finding just the base version is misleading.

**Keep separate disc roots.** All eight LAB names occur under each disc's `OUTLAWS/` folder. SHA-256 comparison confirmed that seven archives are byte-identical across discs. Only `OLGEO.LAB` differs. Preserve those two files independently, even if common assets are deduplicated. Select geometry by story disc and keep the patch as a separate lookup layer. Never overwrite one disc's geometry with the other.

| Archive | Directory entries | Verified content |
|---|---:|---|
| `OUTLAWS.LAB` | 99 | Main story, training route, messages, fonts, PCX, NWX, keyboard and sound lists, physics files for air, water and default behavior |
| `OLGEO.LAB` on CD 1 | 81 | 15,133,386 bytes, 11 maps with both text and binary geometry and object records |
| `OLGEO.LAB` on CD 2 | 139 | 23,448,960 bytes, 20 maps with both forms. Six map names shared with CD 1. All 46 common directory names have identical payloads |
| `OLTEX.LAB` | 806 | 773 PCX images and 33 ATX animation definitions |
| `OLOBJ.LAB` | 630 | 395 ITM, 228 NWX and seven 3DO files |
| `OLWEAP.LAB` | 120 | 69 ITM and 51 NWX files |
| `OLSFX.LAB` | 239 | Mono PCM WAVE, 8 or 16 bits. Rates include 10,989, 11,025, 22,050 and 22,255 Hz |
| `OLTAUNT.LAB` | 1,236 | Mono PCM WAVE, 8 bits at 11,025 Hz |
| `OLPATCH2.LAB` | 451 | Ten additional binary map/object pairs without corresponding text pairs, campaign definitions, changed assets and a separate `INDY.LVT` |

All 16 physical LAB directories have the `LABN` signature and little-endian version `0x00010000`. The 16-byte header and 16-byte directory entry interpretation below passed name termination and file bounds checks on all 7,382 entries. This establishes that the existing TFE layout is a useful starting point. It does not validate TFE's stream implementation.

Preserve entry order and original names. The patch contains two identical copies of `FCPLNK06.PCX`. Thirteen patch names collide with the union of the base sets and have different payloads, including `SCONCE.NWX`, `INDY.LVT`, `TOWN_2P.ITM`, six checksums, messages, credits and version metadata. Log all candidates. Prefer the patch as a test hypothesis. Verify original precedence before relying on it, especially when patched text and base binary coexist.

### Campaign and test maps

`OUTLAWS.LAB → OUTLAWS.RCS` contains an RCP 1.0 story with nine LEVEL entries, nine MOVIE entries and a credits movie. Every referenced file resolves on the specified disc. The handoff occurs **after CANYON and its following movie, before MILL**. The first movie is `IN_SHB.SAN`. Across both discs, 12 loose SAN files have an `ANIM` signature. Screen playback and music selection remain untested. The training route in `SHERIFF.RCA` points to `OFFICE` on CD 2.

Counts below come from the base text records. A vertical link is one sector with a nonnegative VADJOIN. A dual link is one wall with a nonnegative DADJOIN. These are directed references, so two sides of an opening can both count. Objects include all placement records regardless of difficulty. INF counts are actual ITEM blocks.

| Order | CD | Level | Sectors | Walls | Floor / ceiling slopes | Vertical / dual links | Objects | INF items |
|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | 1 | HIDEOUT | 416 | 3,729 | 21 / 32 | 8 / 47 | 477 | 18 |
| 2 | 1 | TOWN | 610 | 6,171 | 30 / 48 | 12 / 177 | 436 | 58 |
| 3 | 1 | TRAIN | 670 | 5,362 | 0 / 0 | 0 / 406 | 223 | 156 |
| 4 | 1 | CANYON | 191 | 1,993 | 73 / 32 | 42 / 61 | 655 | 18 |
| 5 | 2 | MILL | 607 | 5,706 | 34 / 4 | 146 / 30 | 347 | 136 |
| 6 | 2 | SIMMS | 322 | 3,391 | 30 / 57 | 10 / 70 | 290 | 19 |
| 7 | 2 | MINER | 492 | 4,596 | 54 / 46 | 2 / 186 | 535 | 27 |
| 8 | 2 | CLIFF | 363 | 3,649 | 77 / 53 | 30 / 40 | 435 | 93 |
| 9 | 2 | RANCH | 679 | 6,034 | 52 / 22 | 0 / 215 | 439 | 50 |

**Recommended progression for debugging**

1. **GALLERY, CD 2** for the first textured frame. It has 76 sectors, 426 walls, 14 placements, one player, 19 power-of-two PCX references, no slopes and no dual or vertical links. Verify a static view before activating its 51 INF items. Its advantage is geometry simplicity, not script simplicity.
2. **SHOOT, CD 2** for the first ramp and double opening. It has 53 sectors, 358 walls, three sloped floors, four sloped ceilings, one dual link, no vertical links and three INF items. Twelve placements use sector ID zero. Check the treatment of those before spawning actors.
3. **HIDEOUT, CD 1** for the first campaign milestone. Every normal story level has dual links. TRAIN avoids slopes but has 406 dual references and 156 INF items, making it a poor initial test.
4. **CANYON, MILL and TRAIN** for slope, vertical-link and dual-link stress, respectively. Test the transition across the disc boundary. Size scratch buffers from measured demand and add overflow diagnostics. Including patch maps, the largest sector count was 911 in CIVLWAR2 and the largest wall count was 8,048 in WHARF. Neither count is a visibility limit.

### Binary and text checks from these discs

A local reader consumed 31 base geometry/object pairs across both discs plus ten binary-only patch pairs. Shared maps count once per physical disc here. That gives 35 distinct binary level names. All 31 base geometry text files declare LVT 1.1. The checks below cover selected fields, not complete semantic equivalence or original engine behavior.

- **Geometry.** All 41 LVB streams started with a zero 32-bit word and the four bytes `.LVT`. The reader consumed each through its final record. The base pairs agreed in record counts and tag correspondence, hexadecimal sector and wall IDs, vertex indices, primary and alternate sector/mirror references, vertex coordinates and slope anchors and values. The coordinate comparison allowed 0.0052 world units for text rounding. The [expanded field comparison](#geometry-field-dictionary) also checked UVs, flags and material fields. Dynamic behavior requires a running game.
- **Record framing.** After the signature, read a little-endian 32-bit tag and one byte of field count. The count is not a byte length. Observed string tags 1, 4, 6, 7, 13, 16 and 25 use terminated strings when present. Sector name tag 16 can have count zero, with no trailing string byte. Shade tag 11 has five 32-bit fields and two final bytes. Other observed geometry fields occupy four bytes each. Do not infer integer versus float solely from the printed text. Tags 33 and 34 carry two anchor indices and a floating-point slope value. Tag 39 has 22 fields. A malformed or unknown record needs a bounded diagnostic.
- **Placements.** All 41 OBB streams began with a zero word and `.OBT`. The observed version, name and object count records precede tag 3 with 11 fields. Read a terminated item name, two 32-bit IDs, six binary32 values for position and orientation, then two 32-bit flag words. The reader consumed 9,977 placements including patch maps. Across 7,760 paired base placements, normalized names, hexadecimal object and sector IDs, both flag words and all six numeric values agreed within 0.0051 for floats. Populate test fixtures with synthetic data having this layout.
- **ID handling.** OBT sector IDs refer to original sector labels, whereas the geometry link fields use numeric indices. Preserve the difference. Six HIDEOUT objects use sector ID zero with no matching label. MINER has two PLAYER records, one with sector ID zero. Do not blindly choose the first or attach every zero to sector array index zero. CANYON contains a ceiling slope with both anchors printed as 4294967295. Preserve this sentinel and determine the intended fallback before dereferencing.
- **Links.** On HIDEOUT, all nonnegative wall destinations and mirror indices were in range. A strict check requiring the reverse wall to point back through either slot flagged 36 directed references. An exact reversed-endpoint test flagged 18. Retain these as investigations, not reasons to reject a retail map. Check asymmetric links, coincident geometry and moving sectors against gameplay.
- **Media.** All 337 NWX files across the four shared archives containing them begin with `WAXF`. This does not imply DF WAX compatibility. OLTEX includes 45 PCX files at 640 × 480, three at 65 × 65 and two three-plane images in its total of 773. Read both pitch and plane count. Do not hard-code an indexed single-plane decoder for every PCX.

### HIDEOUT regression checks

| Test | Result from the files | Consequence for TFE |
|---|---|---|
| Player location | One PLAYER placement. Its sector label `36A11` resolves to zero-based sector 410. A 2D point-in-polygon test places the spawn inside that 21-wall sector. | Use the record as a repeatable camera anchor. Do not confuse the hexadecimal label with a sector ordinal. |
| Vertical convention | The spawn Y equals the sector floor at −3, with ceiling at +45. All 416 sectors have floor Y below ceiling Y numerically. | TFE's downward-positive convention needs an explicit conversion. Test negating heights, actor Y and vertical motion together. Validate pitch, slope signs and offsets separately. Some later maps include zero or inverted initial gaps. |
| Materials | All 85 directly named PCX and two ATX resources resolve in OLTEX. The two animations reference another ten images. Three frames of `HAWNCRTI.ATX` are 640 × 480. | The three nonzero regions measure 64 × 64 each. Test the logical extent and UV alignment through every animation state before changing the GPU size limit. |
| Sector details | Three palette names, three colormap names, 13 shades and 132 floor-offset records. MILL contains 519 floor offsets as well. | Preserve per-sector selections and multiple surface records. Resolve the PCX resources in OUTLAWS.LAB and test row selection. |
| Items | Four placement names lack an exact same-name ITM in the eight archives. GREY4 and STOOL have same-name NWX files. BGY8S and SWIND need further lookup. | Track visual and behavior lookup independently. Check aliases, level-local definitions and conditional spawning. A failed filename guess is not proof of missing game data. |
| Scripting | The INF header gives 200 items. Actual content has 18 ITEM blocks, 17 elevator classes and five trigger classes. | Parse bounded blocks through end of file. Treat the declared count as a hint until its meaning is verified. Prioritize movement, rotation, ceiling motion, explosions, light changes, wall scrolling, standard and single triggers. |

### Format reference checked against the CDs

Sources for field interpretation are pinned to [Drover 597de72e](https://github.com/cckrause/drover-engine/tree/597de72e05c890ccd272263ec0517e5b17c29295/src/assets). Use the file descriptions below to write independent readers in TFE. **Measured** means verified against this disc set by local probes. **Interpretation** means a candidate meaning or lookup behavior from the reference engine. Equivalent byte layouts do not establish original gameplay behavior.

#### Archive resource types and selection

[LAB reference](https://github.com/cckrause/drover-engine/blob/597de72e05c890ccd272263ec0517e5b17c29295/src/assets/lab.zig) · [Level reference](https://github.com/cckrause/drover-engine/blob/597de72e05c890ccd272263ec0517e5b17c29295/src/assets/level.zig)

**Measured.** The final four bytes of each 16-byte LAB entry are a useful type discriminator. Preserve the original four bytes. Reading them as a little-endian integer and displaying the most significant character first gives the mnemonic in the second column.

| Bytes as stored | Mnemonic | Observed use |
|---|---|---|
| `FTVL` / `FTBO` | `LVTF` / `OBTF` | Geometry and object placements respectively. Text and binary share the same type within each pair. |
| `MTXT` / `PXCP` | `TXTM` / `PCXP` | World PCX textures versus palette and colormap PCX resources in the base archives |
| `FXAW` / `FXTA` | `WAXF` / `ATXF` | NWX animation banks and ATX surface animation definitions |
| `METI` / `FFNI` | `ITEM` / `INFF` | ITM definitions and INF scripts. Some RCM files also carry the item tag. |
| `TNFN` / `DVAW` | `NFNT` / `WAVD` | LAF fonts and WAVE resources |
| Four zero bytes | Untyped | Ordinary files and some patch resources. Do not discard them. |

**Interpretation.** Drover takes the first matching entry within an archive and prefers binary geometry over text. Test these separately from cross-archive patch precedence. For each request, log name, expected role, supplying archive, original directory index, detected format and competing candidates. A regression case is the patch's text-only change to INDY alongside the base binary.

#### Geometry field dictionary

[Text format reference](https://github.com/cckrause/drover-engine/blob/597de72e05c890ccd272263ec0517e5b17c29295/src/assets/level_text.zig) · [Binary format reference](https://github.com/cckrause/drover-engine/blob/597de72e05c890ccd272263ec0517e5b17c29295/src/assets/level.zig)

**Measured.** Across 31 paired base files, all **357,458** LVB records had matching normalized LVT values under the following interpretation, including texture transforms, flag words and materials. Compare names case-insensitively and integers as 32-bit patterns. The largest observed absolute floating-point difference was below 0.00012. The comparison treats repeated CD maps as separate inputs. Patch-only binary maps have no paired text check.

Fields below are in file order. A word means four little-endian bytes. Use binary32 for floats. Treat indices with a possible missing value as signed, preserve both flag words as unsigned, and convert hexadecimal text IDs explicitly. Text names can be empty in sector headers.

| Decimal tag | Payload after tag and field count |
|---|---|
| 0, 1, 2 | Format major/minor words, level name string, level version pair respectively. Keep the two parts of a version separate. A path in the level name is metadata, never a path to open. |
| 3–7 | Palette count, repeated palette name, colormap count, repeated colormap name, music resource name |
| 8–11 | Two parallax floats, four light-source floats, shade count, then shade records of five words and a mode character with terminator |
| 12–16 | Texture count, texture name, sector count, sector ID, optional sector name |
| 17–25 | Ambient level, palette index, colormap index, friction float, gravity float, elasticity float, three velocity floats, vertical sector index, floor sound string |
| 26–27 | Floor and ceiling. Each holds height float, texture index, two offset floats, rotation float |
| 28–29 | Floor and ceiling overlays. Each holds texture index, two offset floats, rotation float |
| 30–32 | Floor-offset count, repeated offsets with height float, texture index, two offset floats and two flag words, then the sector's two flag words |
| 33–34 | Optional floor and ceiling slope. Each holds anchor sector index, anchor wall index and slope value as a float |
| 35–38 | Layer **float**, vertex count, repeated X/Z float pairs, wall count. RANCH contains fractional layers. |
| 39 | Wall ID, two vertex indices, four material triples in middle/top/bottom/overlay order, primary sector and mirror, alternate sector and mirror, two flag words and light. Each triple is a texture index and two float offsets. |

**Measured.** In all 41 binary maps, bits 30 and 31 of sector flag word one predict the presence of the floor and ceiling slope records respectively. There are 1,160 floor and 1,169 ceiling records counting duplicates. The angle fields need distinct conversions. HIDEOUT contains surface rotations near 90 and slope values from −1,184 to 2,819.

**Interpretation.** Treat texture rotation and OBB orientation as degrees. Test slopes as already expressed in angular units, roughly 16,384 units per revolution. Never pass the same conversion over both. Validate sign and magnitude against a measured ramp in the original game before choosing the final TFE convention. Test these candidate masks with a controlled level before translating flags.

| First flag word | Candidate meanings from the format reference |
|---|---|
| Sector | `0x80` underwater, `0x800` rippling floor, `0x02000000` secret, `0x10000000` rail |
| Wall | `0x1` middle texture across opening, `0x4` horizontal flip, `0x20` translucent, `0x800` blocks movement, `0x2000` blocks enemies, `0x4000` shatters, `0x8000` responds to shots |
| OBB placement | `0x1` sound source, `0x8` model, `0x10` physics |

[Difficulty reference](https://github.com/cckrause/drover-engine/blob/597de72e05c890ccd272263ec0517e5b17c29295/src/difficulty.zig) · [Item format reference](https://github.com/cckrause/drover-engine/blob/597de72e05c890ccd272263ec0517e5b17c29295/src/assets/item.zig)

**Interpretation.** The second OBB flag word packs difficulty availability into its high nibble. Test bits 28, 29 and 31 for Good, Bad and Ugly. Keep bit 30 intact. In HIDEOUT these three masks select 439, 435 and 420 of 477 placements respectively, before other spawn rules. GALLERY selects all 14 for each. Both MINER player records have the same high nibble, so difficulty cannot disambiguate them. For ITM records preserve field order, duplicates and partially filled data. Test last-definition-wins lookup and compare declared counts with parsed fields before enforcing equality.

#### Palette lookup and padded textures

[Texture reference](https://github.com/cckrause/drover-engine/blob/597de72e05c890ccd272263ec0517e5b17c29295/src/assets/texture.zig) · [PCX reference](https://github.com/cckrause/drover-engine/blob/597de72e05c890ccd272263ec0517e5b17c29295/src/assets/pcx.zig)

**Measured.** Append `.PCX` to each base level's palette and colormap names and look up the result case-insensitively in OUTLAWS.LAB. All 18 distinct base names resolve to 256 × 128 indexed images. For HIDEOUT the names are HIDEOUT, UWHIDOT and A51PAL. Use the trailing 768 RGB bytes as the palette candidate and the 32,768 decoded indices as the colormap candidate. Keep palette and colormap selectors distinct. Test which rows correspond to light levels before adapting DF's colormap code.

Five additional names resolve only in the patch. C1PAL, Y1ICMAP, Y1IUWCMP and R1CMAP have the expected dimensions despite zero directory types. WHARF also lists OLMRAW01, sized 191 × 180. Its sectors select indices 0 and 1 in the base records, leaving that third slot unselected there. Validate resources on use and log unexpected dimensions. Never reinterpret an arbitrary PCX as a colormap based on its name alone.

**Unresolved texture names.** Direct case-insensitive lookup of tag 13 in OLTEX and OLPATCH2 missed 12 references across the base files and 41 in the additional patch maps. These counts include repeated names and unused slots may be present. Test empty stems such as `.PCX`, DOS short names such as `GWTRAI~1.PCX`, and aliases. Trace actual material use before treating these as missing assets. This is separate from the palette lookup above.

**Correction to the GPU assessment.** Container size is not the repeat size. The 45 oversized 640 × 480 world texture files in OLTEX all have their nonzero indices confined to a rectangle at the top left. The following measurements concern indexed data before applying a palette.

| Nonzero bounding rectangle | Files | Examples |
|---|---:|---|
| 64 × 64 | 17 | All three HAWNCRTI animation images and GWWN647 |
| 128 × 64 | 14 | GWWN1287 |
| 127 × 64 | 7 | Check for an intentional transparent final column before inferring a repeat period |
| 32 × 64 | 7 | Verify origin and vertical orientation at a wall seam |

This makes HIDEOUT a promising first test for the existing power-of-two world texture path. Preserve the source bounds and logical origin separately. Test the candidate 64 × 64 region without scaling the entire canvas. Do not trim every transparent border. The three 65 × 65 OLTEX images actually occupy their full dimensions, with a 66-byte scanline stride. The 45 padded examples do not establish how to handle these or the three-plane PCXs.

#### NWX and LAF layouts

[NWX reference](https://github.com/cckrause/drover-engine/blob/597de72e05c890ccd272263ec0517e5b17c29295/src/assets/nwx.zig) · [LAF reference](https://github.com/cckrause/drover-engine/blob/597de72e05c890ccd272263ec0517e5b17c29295/src/assets/font.zig)

**Measured NWX structure.** All 337 banks, counting the shared archives once and the patch separately, use WAXF version words 2 and 1. Their 32-byte headers contain two scale floats followed by three file-relative offsets at bytes 20, 24 and 28. Each target starts with a four-byte tag, record count and section length including its 12-byte header. All section boundaries and part-to-cell indices checked out.

| Section | Verified record shape |
|---|---|
| CELT | Sequential index, payload byte length, width, height and flags followed by the payload. Bit 0 selects columns when set and rows otherwise. Each line starts at a little-endian word offset relative to the payload start. |
| FRMT | Sequential index, two signed offsets, two additional words and a part count. Each 16-byte part holds a cell index, two signed offsets and flags. Test bit 8 as horizontal mirroring. |
| CHOT | Sequential index, length measured from the length field, four metadata words, direction count, words per direction, then 16-bit sequence words. The observed length is 28 plus twice the total number of sequence words. Never treat every word as a frame ID. |

For a packed cell line the upper seven control bits encode run length minus one. The low bit selects one repeated byte when set and a literal span otherwise. Verify every offset, input span and output extent. The local checker consumed **316,736 lines in 4,101 cells** with exact output lengths. It also checked 4,620 frames, 4,620 parts and 2,367 sequences with 32 directions each. This validates byte boundaries only. Direction order, sprite orientation, pivots, opacity, mirroring, timing and command behavior still need visual or event tests.

**Measured LAF structure.** The ten fonts have a 32-byte header. Bitmap byte count is at offset 4, height and baseline at 8 and 12, and inclusive first and last character codes at 24 and 28. The character range determines the number of 16-bit mapping entries and subsequent 16-byte glyph slots. Each slot contains a bitmap-relative offset, a metrics word, width and height. The bitmap follows all slots. All 2,400 mappings and glyph extents were in range. Preserve the metrics word until spacing and bearing tests confirm the signed components.


### Reproducible inventory

For the Gallery subset, prepare CD 2 and run `python3 scripts/test.py` from the Outlaws checkout as described in the README. The wider inventory came from local research scripts in the original Dark Forces workspace under `build/ol-research/`. Those scripts and inventories are outside the public repositories. A portable inspector for all levels remains a separate task.

Proposed host tool, **not implemented**. Have it stream the directory first and decode assets only when explicitly selected.

```sh
ol-inspect inventory --root "$OL_DATA" --out "$OL_WORK/inventory.json"
ol-inspect dependencies --inventory "$OL_WORK/inventory.json" --level "$LEVEL"
ol-inspect validate --inventory "$OL_WORK/inventory.json" --level "$LEVEL"
```

Record source edition, archive relative path and digest, entry index, original name, normalized lookup name, offset, length, type bytes, detected signature and dependencies. Report duplicate names with both origins. Test identical, case-only and conflicting entries. Determine lookup priority by observed results with and without patches. Never rely on filesystem enumeration order. Keep inventories, extracts, saves and captures outside tracked paths. For a different edition, check the first mission ID and disc assignment again before using the table above.

### Harden the existing LAB reader before using it

Start at `TFE_Archive/archive.cpp`, `TFE_Archive/labArchive.{h,cpp}` and `TFE_FileSystem/filestream.h`. The current reader describes a 16-byte header with magic, version, file count and string-table length. Each 16-byte entry has a name offset, data offset, length and four type bytes. A string table follows the directory. Check the observed signature, byte order, offset bases and version at runtime before trusting any table lengths. Cross-check with [independent LAB documentation and tools](https://github.com/glampert/outlaws-re).

| Observed issue in our fork | Required test and behavior |
|---|---|
| Table pointers lack safe initial values and `close()` frees without resetting them. | Construct and destroy unopened, fail an open, close twice, reopen and destroy. Clear counters, pointers and file state on every path. |
| `open()` trusts counts, lengths, name offsets and read sizes. | Check header and directory bounds in wide arithmetic before allocating on ARM32. Require a terminator within the string table and every payload within the file. Reject truncation and overflow. |
| `readFile()` clamps to total length and advances by the requested amount. | After a partial read or seek, cap by remaining bytes and advance by bytes actually read. Put two distinguishable entries back to back. A read at the end of the first must return zero. Test the default size of zero. |
| `getFileIndex()` and `fileExists(name)` clear the current entry. The active stream is shared. | Look up B while reading A and finish A intact. Either serialize reads or give streaming audio and movies independent handles. Check failed opens and seek results. |
| An invalid seek resets the logical offset to zero without repositioning the stream. The indexed getters lack index bounds checks. | Check negative, end-relative and past-end positions in release builds. Preserve TFE's agreed seek convention. On failure keep both offsets unchanged. Reject indices at or above the entry count. |

Use generated miniature LABs and sanitizer-enabled host tests. Do not make a game installation a dependency of these tests.

## 3. Level data, slopes and stacked rooms

### Decode without losing information

`TFE_Jedi/Level/level.cpp::level_load()` currently invokes level scripts, geometry, objects, INF and DF goals. The DF path can succeed after ignoring some subordinate results. Give Outlaws its own staged loader. Resolve links and validate critical resources before publishing a new level.

1. **Identify the payload by signature.** `TFE_Jedi/Level/levelBin.cpp` recognizes DF LVB and VER chunks with versions 19–20. The [OutlawsX binary reader](https://github.com/Zbyl/OutlawsX/blob/8f8a74ea2b4681f23c6705507334c09a481f75c9/OutlawsLib/Lvb.cpp) describes a zero word followed by `.LVT` and typed records. Check actual files. Raising the DF version limit will not handle that layout.
2. **Parse one format at a time.** Begin with the paired LVT and OBT text records. Use the paired binaries as a check, then support the ten extra binary-only levels. Use a common intermediate level record with source locations, stable IDs, raw flags and unknown fields. Compare equivalent text and binary records where both exist. Keep runtime independent of conversion tools.
3. **Resolve in a second pass.** Index original sector and wall IDs independently of array position. Resolve texture slots, slope anchors, alternate destinations, reciprocal links, object references and script targets. Detect invalid indices, ambiguous names, broken loops, zero-length edges and conflicting mirrors. Report the archive, record and offending reference.
4. **Build the world.** Convert validated records into Jedi sectors, walls and objects with optional Outlaws data keyed by stable ID. Keep the DF flat-sector fast path. Resolve the player's spawn, difficulty and owning sector before starting scripts. If a necessary feature is unknown, stop mission startup with a useful diagnostic. A marked placeholder is acceptable only in an explicit inspection mode.

Use the [LVT grammar](https://github.com/Zbyl/OutlawsX/blob/8f8a74ea2b4681f23c6705507334c09a481f75c9/OutlawsLib/antlr/LvtParser.g4) as a checklist. Preserve global palettes, colormaps, shade records, light source, parallax and music. Preserve per-sector ambient light, palette and colormap selection, gravity, friction, elasticity, velocity, floor sound, floor offsets, surface angles, overlays, slopes, layer and vertical connection. Preserve wall top, middle, bottom, overlay, lighting, flags and both destination/mirror pairs. Confirm angle units, coordinate handedness, negative sentinels, texture scale and per-version differences from data.

### Share the geometry rules

[TFE's slope work](https://github.com/TheForceEngine/TheForceEngine/blob/6eb608f67ba0e0f302a2fcf030c6e66d7f3ff465/TheForceEngine/TFE_Jedi/Level/rslope.h) introduces hinge references, plane evaluation and optional slope fields. The [branch comparison](https://github.com/TheForceEngine/TheForceEngine/compare/38d3d78566ef6655a99e10bc3a98fb396a842f6b...6eb608f67ba0e0f302a2fcf030c6e66d7f3ff465) showed 17 commits unique to it and 90 behind the inspected master. Much of the change is editor work. Review `rslope.cpp`, `rslope.h`, `rsector.h` and `level.cpp` selectively. Our fork currently has slope flag bits, which do not by themselves change floor height. Check build registration, save serialization and derived state independently.

- Provide a shared query for floor and ceiling at world X/Z. Derive a plane from the verified anchor sector, wall, endpoint order and angle. For an unsloped surface return its existing constant. Recompute dependent planes when an anchor moves or rotates. Test the two hinge endpoints and a third point on each side.
- TFE's current convention increases Y downward. For a single opening at a point use the larger ceiling Y and smaller floor Y of the two regions. The gap must be positive. Test a body's entire height and swept radius separately. Sample both ends of a wall and split where plane ordering or clearance changes. Neither a midpoint nor one height per sector suffices.
- `TFE_Jedi/Level/rwall.h` exposes one `nextSector` and `mirrorWall`. Resolve `DADJOIN/DMIRROR` separately. Preserve `VADJOIN` separately from wall connections. Establish from real levels which links allow passage, sight, bullets or sound and when. Test whether overlapping footprints connect at the queried height.
- For stacked rooms, resolve ownership from position, height and current connectivity. Traverse with a clipped opening and incoming link. A sector can be visible through two disjoint windows. Guard cycles and record capacity overruns. Never substitute a full-height rectangular portal when the opening closes at one end.
- Give collision, visibility, hitscan, projectile motion, enemy sight, automap and light propagation the same surface and opening queries. Select distinct masks for glass, grates, water and scripted barriers according to observations. Dirty derived data after movement, breakage and loads.

**Synthetic fixture set.** A flat room, a ramp, a sloping ceiling, two slopes crossing on an edge, an overhead walkway with a second route below, two windows into one room, a water transition, a moving lift and a hinged door. For each, save expected heights, open intervals, hit positions, visible regions and the player's final sector. Verify both travel directions and a save/load halfway through motion.

## 4. Asset decoding and presentation

Keep original IDs and raw indexed pixels until the rendering boundary. Identify the owner of every allocation and invalidate cached references on level unload. The [OutlawsX texture notes](https://github.com/Zbyl/OutlawsX/blob/8f8a74ea2b4681f23c6705507334c09a481f75c9/Textures/oltex.md) and [OutlawsVR format overview](https://github.com/outlawshub-arch/OutlawsVR#how-it-works) offer useful leads. The latter targets the remaster, so verify every assumption against the original.

| Asset family | Work to do | Acceptance test |
|---|---|---|
| PCX, palettes, colormaps and shade data | Inspect bit depth, planes, bytes per line, compression, palette location and transparency per asset class. Decode bounded scanlines, retaining logical dimensions independently of row padding. Compare with `TFE_Asset/paletteAsset.cpp`, `colormapAsset.cpp` and `TFE_Jedi/Level/rtexture.cpp`. | Odd-width test image, truncated run, masked sign, wall in two light levels and a palette transition. No adjacent-row bleed or missing pixels. |
| ATX animated surfaces | The [ATX grammar](https://github.com/Zbyl/OutlawsX/blob/8f8a74ea2b4681f23c6705507334c09a481f75c9/OutlawsLib/antlr/AtxParser.g4) suggests rates, texture changes, sound cues, jumps and stops. Determine tick units, trigger behavior and whether instances synchronize. Bound work per tick. | Two instances of one switch, stop and resume, pause, save during animation and a jump loop with no delay. Sound should fire once per event. |
| Item definitions, object placement and NWX sprites | Identify which files define an archetype, an individual placement and a visual. Verify frame bounds, compression, facing order, pivot, mirrored views, transparency, world scale and action transitions. Start with `TFE_Jedi/Level/robject.cpp`, `robjData.cpp` and `TFE_Asset/spriteAsset_Jedi.cpp`. | One static pickup and one turning actor. Inspect every available direction and animation at a doorway. Position and collision must survive an animation change. |
| Models, weapon layers, fonts, HUD and map | Inventory actual model types before choosing an adapter to `TFE_Asset/modelAsset_jedi.cpp`. Establish coordinate systems, handedness and materials. Identify UI font metrics, anchors and logical canvas separately from world resolution. | One prop, legible ammunition counter, aligned muzzle and crosshair, inventory selection, overlaid map and scope mask at 4:3 and wide aspect ratios. |

Do not reinterpret an NWX byte buffer as a Jedi WAX. Normalize decoded views into a small frame description or construct compatible owned cells only after validating their semantics. Keep actor state on the instance, even when many instances share one asset. The DF lamp bug is the regression example. Changing one object's state must not change its neighbors.

### Pinedra rendering changes

Read `port/game.cmake` first. The GPU build selects `rclassicGPU`, `rsectorGPU`, `frustum` and `sbuffer` from `TFE_Jedi/Renderer/RClassic_GPU/` alongside our fixed-function backend. Desktop shader work does not automatically reach MiSTer.

| Current path | Assumption to remove for Outlaws |
|---|---|
| `rsectorGPU.cpp::pinedra_traverseScene()`, `frustum.cpp`, `sbuffer.cpp` | Visibility can discard the second opening before a triangle reaches the GPU. Track portal bounds through traversal, clip sprites and models as well as walls, and instrument rejected paths. Use a diagnostic all-geometry depth test on a tiny synthetic map to isolate traversal errors. |
| `port/Gpu3D.cpp::segment()`, `flat()`, `polygon()` | A cached top/bottom pair and a horizontal fan are insufficient. Evaluate the plane at each clipped vertex, including the camera X/Z fan vertex. Split crossing wall bands, preserve UVs across clip cuts and support rotated surfaces and overlays. Verify the DF factor of eight against a measured texture repeat. For holes or overlapping layers test triangulated sector surfaces clipped to the opening. |
| `port/PinedraGL.h::supported()`, `bindMaterial()`, `setTable()` | Current world textures require power-of-two dimensions up to 1024. Count rejected assets. Preserve logical repeat and offset when padding or remapping. Check a 64 × 66 source before adopting any crop rule. Mask index zero and DF glow entries 1–31 are title assumptions. Key palette and colormap state correctly when two sectors share image data. |
| `port/Gpu3D.cpp::billboard()`, `drawMesh()`, `skyCylinder()` | Verify sprite pivot and depth at slope edges, model orientation and sky parallax. One sky texture per frame may be insufficient. Check water surfaces from above and below and order translucent draws explicitly. |
| `collectLights()`, `propagate()`, `projectLights()`, `port/PinedraLights.h` | DF asset names, flat receiver axes and single-opening shadow volumes are unverified here. Start with authored lighting. Treat a gameplay lamp and level light switches independently of optional enhanced lights. Add plane-aware projection and occlusion only after the base image is correct. |
| `port/Renderer.Pinedra.cpp`, `port/PinedraVideo.cpp` | Reuse SDL presentation, frame pacing and integer UI scaling where they fit. Ensure one owner draws the HUD and weapon. Map the right stick and R3 through the active letterbox and canvas. Keep overlays responsive when gameplay is paused. |

Target one supported world renderer initially. A host-side wireframe, height probe and ID buffer are sufficient diagnostics. DF Classic Fixed and Float have their own wall and plane paths. Keep F10 from selecting an incomplete Outlaws renderer. Avoid shipping duplicate backends or editor code in an Outlaws package. Start with nearest sampling and optional enhancements off. Then test filtering, mipmaps, MSAA, bloom and enhanced lighting individually.

## 5. Scripted world and mission state

`TFE_Jedi/InfSystem/infSystem.cpp` depends on DF player, HUD, sound, agent, automap, mission and timing code. Reuse its proven mechanics only where a trace agrees. An Outlaws trigger must never alter a DF agent or display DF key messages.

1. Parse the level's script and object files without executing them. Keep source record, stable target ID, class, arguments and raw masks. Inventory each distinct operation and count uses per mission. Begin with the [INF grammar](https://github.com/Zbyl/OutlawsX/blob/8f8a74ea2b4681f23c6705507334c09a481f75c9/OutlawsLib/antlr/InfParser.g4). Confirm what any CMM, item or other auxiliary records control before assigning semantics.
2. Resolve level, sector and line targets against original names and wall IDs. Bind linked movers, stop destinations, switch clients, required keys, event and entity masks. Report unknown object filters, numeric messages and missing targets. Preserve raw values instead of collapsing them into DF enums.
3. Exercise one use-activated door first. Trace the input edge, target selection, eligibility, event delivery, movement start, position at each tick, wait and return. Test repeated use, obstruction, moving riders and a save mid-cycle. Use simulation time independent of presentation rate.
4. Add lifts, linked sectors, pressure and crossing triggers, keyed switches, projectile hits, breakable walls, lighting changes, wakeups and completion as the selected level requires. Determine same-tick event order, cancellation and reactivation from observed outcomes. Put a diagnostic bound on cycles.
5. On changed geometry, update contacts, openings, visible bounds, textures, actor membership, sound paths and light caches. Inspect `TFE_Jedi/Level/rsector.cpp` and `port/Gpu3D.cpp::invalidateLightGeometry()`. A door must agree across sight, passage, bullets and lighting on the same tick.
6. Implement an Outlaws objective ledger. Record the cause of each transition and the next campaign action. Compare the regular route, an alternate route and a reload before the final trigger. A reachable exit alone does not prove a mission can finish.

Suggested development trace columns are tick, source ID, event, target ID, resolved action, old state, new state, reason and source location. Make traces opt-in and keep file I/O out of the steady-state frame loop. A viewer may list unhandled operations. A campaign build must flag progression blockers before declaring support.

## 6. Movement, combat and actors

**Simulation clock.** Measure original turn rate, travel distance, jump duration, projectile travel and door timing against elapsed time. Determine the original tick behavior before choosing constants. Do not inherit DF's tick rate by assumption. Repeat the same recorded inputs at 30, 60 and uncapped presentation rates. Compare state at matched simulation ticks. Verify pause, a long frame and repeated single presses.

**Movement.** Start at `TFE_Jedi/Collision/collision.cpp` and `TFE_DarkForces/playerCollision.cpp`. The shared file already includes DF player collision. Separate reusable wall intersection and response from title-specific body radius, eye height, crouch clearance, gravity, stepping and friction. Test run, slow walk, diagonal motion, jump, crouch, sliding along corners, falling, swimming, a moving platform, a closing ceiling and a slope ending at a wall. Check edge cases where a body spans two sectors. Log the contact normal and owning sector. Compare measured movement against world distances, not screenshots alone.

**Combat.** Use the [LucasArts controls](https://www.mocagh.org/lucasfilm/lucasartsarchives3-manual.pdf#page=62) to define experiments. Inspect `TFE_DarkForces/weapon.cpp`, `weaponFireFunc.cpp`, `projectile.cpp` and `hitEffect.cpp` for integration points. Keep Outlaws weapon rules, item consumption, timing and effects separate.

| Order | What must be established |
|---|---|
| Pistol and one target | Separate loaded and reserve ammunition. Observe single shots, held fire, secondary action, manual reload, empty click, interrupted reload, weapon switch and pickup during reload. Trace exactly when a round is spent, damage applies and the HUD changes. |
| Rifle and scope | Confirm scope ownership, toggle, field of view, aim sensitivity, mask alignment and firing through narrow openings. Compare impact point and crosshair with pitch and widescreen enabled. |
| Shotguns | Verify the single-barrel, double-barrel and sawed-off variants independently. Measure ammunition per action, spread, pellet damage and reload order. |
| Fists, knife, dynamite and Gatling gun | Distinguish melee from thrown attacks. Observe knife recovery, fuse state before and after throwing, bounce, obstruction of blast damage, rapid fire and the rules for switching away. Verify remaining fuse time after reload. |
| Inventory and damage | Trace health, ammunition caps, keys, lamp, consumables, secrets, item use and drop, death and restart. Determine what survives a mission boundary. |

**AI.** Read `TFE_DarkForces/Actor/actor.cpp`, `actorSerialization.cpp`, `generator.cpp`, `logic.cpp` and `pickup.cpp` as examples of engine services. Begin with one enemy and one difficulty. Record placement, initial facing, alert from sight or sound, loss of contact, movement, shot origin and hit, damage response, death, corpse, drops and trigger notifications. Test doors and stacked rooms where sight and sound take different paths. Then inventory other actors, special encounters, generators, scripted movement and difficulty filters. Persist random state and pending actions when saves require them. Do not tune a single mission by hard-coding its actor names or coordinates.

**Controller layout proposal.** Keep the existing MiSTer conventions for movement, aiming, Select for engine settings, Start for pause, R3 for a menu click and triggers for primary and secondary actions. Reserve an independent reload button. Provide reachable use, jump, crouch, weapon cycling, item selection/use, lamp, map and scope. Check menus, remapping and analog dead zones at 640 × 480. Clicking a stick must not discharge a weapon on return to play. Start in `TFE_Input/inputMapping.cpp` and the game-specific action layer. Never overwrite an existing DF mapping.

## 7. Sound, films and campaign flow

| Area | Inspect and implement | How to verify |
|---|---|---|
| Sound effects and speech | Inventory actual container signatures and codecs, sample rates, channels, block alignment, loop points, language and event ownership. Test one short effect through `TFE_Audio/audioSystem.cpp` and `audioDevice.cpp`. Do not assume DF's VOC decoder or iMUSE command set covers these assets. | Fire, open a door, alert an enemy, move behind a wall, pause and reload. Record missing or duplicate events, short reads, mix time and underruns. Stop voices whose owning sector or actor disappears. |
| Device and scheduling | `TFE_Audio/audioRate.h` selects 48 kHz on Pinedra. Keep one device rate. Convert short effects once where sensible and stream long content through bounded buffers. Keep archive I/O, decoding and allocation out of SDL's callback. Compare the existing audio-core 1 and driver-core 0 defaults with measured behavior. | Log requested and obtained format, callback interval, minimum buffer fill, clipping and dropped frames. Measure with audio on and off in the same scene. Do not equate headless dummy output with working HDMI sound. |
| Music | Determine how the selected edition identifies tracks, disc changes, looping, pause and mission transitions. Support only local media the player provides. Do not assume a LAB-only install contains every track. | A missing optional track gives a clear diagnostic and silence. Verify fades, resuming after menus, a level transition and stopping on exit with an authorized installation. |
| Cinematics | Inspect movie signatures, frame formats, palettes, timing, audio and subtitle metadata. Investigate SAN/SMUSH where present. DF's `TFE_DarkForces/Landru/` and `TFE_Asset/ogvPlayer.cpp` are integration references. Establish codec coverage separately. | First and last frame, A/V sync over a long scene, skip during decoding, skip before audio starts, pause and volume. Return input, palette, display and sound ownership even on decode failure. |
| Menu and campaign | Resolve story data, difficulty, mission IDs, cutscene triggers, disc changes, mission results, inventory carry-over and next-level selection. Keep the direct-load harness independent of campaign startup. | Fresh profile → start → mission → save → exit process → load → complete → next mission. Repeat across the first media boundary. Test failure, death, retry, missing media and cancellation. |

## 8. Saves and rollback

`TFE_Game/saveSystem.cpp` already chooses a per-game directory and rotates two quicksaves. Its header calls `getLevelName()`, `getLevelId()` and `getModList()` before taking string lengths. The defaults in `IGame` leave the output buffers untouched. Return valid terminated values, including an explicit empty mod list when appropriate. Route quicksave errors through the current game's UI. Only enable `canSave()` at a stable simulation point.

- Give the Outlaws payload a title tag, independent schema version, level ID and a compatible content fingerprint. Validate header, counts, links and required dependencies before replacing the current session. Reject DF, incompatible or truncated data without losing the running mission.
- Save stable IDs for original and spawned objects. Inspect `TFE_Jedi/Serialization/serialization.cpp`, `TFE_Jedi/Level/robjData.cpp` and `TFE_Jedi/InfSystem/infState.cpp`. Persist player position and sector, inventory, loaded rounds, weapon phase, active projectiles, enemy state, timers, event queue, objectives, movers, broken surfaces, texture phases, campaign decisions and random state.
- Restore the base level first, apply world changes, resolve references, rebuild collision, portal and light caches, then resume tasks and sound. Recompute derived slope planes. Never persist pointers, GPU names, audio handles or wall-clock deadlines.
- Write to a temporary file in the save directory, finish and validate it, then replace the chosen slot. On limited RAM, preflight dependencies and preserve a rollback snapshot before tearing down the live session. Measure peak memory during this operation.
- Test mid-reload, mid-door, enemy alerted, explosive in flight, destroyed object and the last trigger before exit. Compare the next 120 simulation ticks after load with an uninterrupted run using the same inputs. Inject write failure, a corrupt save and a missing archive. Confirm DF saves and settings remain byte-identical.

## 9. Milestones and acceptance criteria

These are proposed implementation units. Keep each independently testable. Stop expanding scope when the next failure is an unresolved data or behavior question.

| Step | Deliverable | Exit condition |
|---|---|---|
| 0 | Separate working branches and baseline | Record both Git SHAs, compiler, SDK, runtime and hardware profile. DF builds and tests pass unchanged. No release pin, PR or installed game is changed. |
| 1 | LAB reader and inventory | Generated valid and malformed cases pass. A local installation yields a dependency report with name collisions, absent assets and the selected mission ID. |
| 2 | Level inspection | Text or binary decoder yields stable IDs, bounds, placements, portal pairs, slope anchors and an annotated overhead plan. Resolve every essential spawn and geometry reference. |
| 3 | Shared spatial queries | Synthetic rooms pass height, aperture, ray and swept-body checks. DF flat-sector results and timings remain stable. Steps 2 and 3 can proceed independently. |
| 4 | Direct launch and textured world | Boot into one real location from the correct spawn, draw walls, slopes, floor, sky and a sprite. Compare fixed camera views. No missing geometry hidden behind diagnostic placeholders. |
| 5 | Traversal and interaction | Walk an agreed route across a slope, operate a door, ride a mover and return. Verify collision and occlusion from both sides. Test controller pause and resume. |
| 6 | Combat encounter | Collect an item, fire, reload, alert and defeat an enemy, take damage and restart. Include audible feedback and a working HUD. |
| 7 | Playable mission | Reach every required objective, save and reload, finish the mission and transition correctly. Record unsupported optional events separately. |
| 8 | Campaign candidate | Test each mission, difficulty, special actor, media boundary, cutscene return, save recovery and clean exit on hardware. Document gaps per edition. |
| 9 | Distribution review | Confirm provenance, permission for all dependencies, separate game-data installation and repeatable builds. Verify fresh install, upgrade, exit and relaunch before proposing a Collection entry. |

### Next steps for game integration

1. Work on the engine's `pinedra-outlaws` branch. Keep `master`, `pinedra-mister`, the Dark Forces standalone release and Collection pins stable during exploration.
2. Build small generated LAB fixtures and a host test for partial reads, failed mounts and archive lifetime. Log the expected failure against the baseline. Fix the reader and run those cases again. No proprietary files are necessary for this step.
3. Compare the TFE inventory against the observed counts in section 2. Start the level inspector with GALLERY, then SHOOT and HIDEOUT. Investigate unresolved links and record which ones block the chosen milestone.
4. Save a private reference sheet with a map coordinate, eye height, view direction, active sector, difficulty, patch level, inputs and expected result for each comparison. Capture the same camera at a doorway, on a ramp, under an overlapping room and near an animated surface.
5. Produce a host-only map report before changing any Pinedra render code. Use the first unexplained difference as the next test. Keep a separate list of data that could not be decoded.

### Repeatable checks

The following are **existing Dark Forces baseline commands** from the Dark Forces standalone root. Use a configured checkout with the pinned SDK, Zig, Docker with ARMv7 emulation and local DF archives for mission tests. Packaging rewrites local build artifacts. Running the engine patch check against an intentionally modified checkout will report differences until the patch is synchronized. Use a clean baseline worktree for comparison.

```sh
git rev-parse HEAD
git -C TheForceEngine rev-parse HEAD
bash scripts/export-tfe.sh --check
bash port/package-game.sh
bash port/test-game.sh
TFE_GPU_3D=1 bash port/package-game.sh
TFE_GPU_3D=1 bash port/test-gpu.sh
# Optional DF mission smoke test with Docker, ARMv7 emulation and local data
bash port/test-mission.sh
```

For the new title, add separate tests. The existing DF smoke observer expects the Secret Base HUD, DF controls and classic renderer transitions. Reuse its headless setup only. Check that release archives contain no player data, original assets, extracted files, private screenshots or debug helpers. Keep both copies of `port/` synchronized when carrying tested changes into a later release. The engine patch check alone does not compare the two port directories.

### MiSTer measurement plan

- Start in a temporary profile with a RAM binary. Preserve a running player's position before any authorized restart. Follow the local MiSTer control skill for hardware access. Do not put backup executables on the SD card.
- Benchmark 640 × 480 first, then 800 × 600 and 960 × 720. Record internal and display resolution separately, actual refresh, VSync, GPU and driver versions, ARM clock, renderer, sound, content revision and effect toggles. Start with VSync on for play. Use uncapped runs only to measure headroom.
- Use matched input sequences in a small interior, across a long outdoor view, through stacked openings, during a firefight and during a scripted light or door change. Warm caches, then repeat each sample twice in opposite configuration order. Record at least 1,000 presented frames per run where practical.
- At 60 Hz one refresh takes 16.67 ms. Report median, 95th and 99th percentile CPU frame times, waits, new frames per refresh, missed refreshes, audio underruns and peak resident memory. Separate simulation, scripting, collision, traversal, geometry submission, texture/palette uploads and present waits. Avoid adding overlapping CPU and GPU intervals.
- Track sectors visited, portal depth, clipped pieces, draw calls, visible actors, decoded sprite bytes, texture evictions and upload bytes. Measure stable scenes versus moving geometry. Optimize only demonstrated hotspots. Keep a scalar reference for any NEON conversion. Verify nearest sampling before changing filtering or mipmaps.
- Repeat DF Secret Base with both classic modes and Pinedra 3D. Check controller menus, a hologram, a broken lamp next to a working lamp, lighting off/on, quickload and audio. No Outlaws-only startup, files or render work should be required by DF.

## 10. Questions to resolve in the first running build

| Question | Evidence that closes it |
|---|---|
| Does the game select the 2.0 patch as expected? | Observe the original build using distinct base and patch versions of a resource. Compare against the logged archive choice. |
| What is the smallest coherent archive set? | Per-mission dependency graph with observed patch priority and a list of optional media. |
| Are text and binary geometry variants equivalent? | Static fields matched for the base pairs. Compare live sector state, rendered seams and object activation after loading each representation. |
| What do dual and vertical links permit? | Position, sight and shot traces from above and below, including a closed opening. |
| What are the units for slope angles, texture rotation, friction, gravity and timers? | Measurements from multiple surfaces or actions, with a second case that was not used for calibration. |
| How are actor placements linked to items, visuals, script messages and difficulty? | One actor traced from file record to gameplay, death, save and restore. |
| Which palette rules and asset sizes violate current GPU assumptions? | Asset histogram and side-by-side captures of a masked edge, lamp, sky, outdoor shadow and rotating or animated surface. |
| Which audio and movie formats are actually needed? | Stream signatures and playback results from this edition, including the first disc handoff. |
| Is the first mission complete? | A reproducible start-to-exit run with no developer shortcuts, no unresolved required events and a successful mid-mission save and reload. |

Update this document with measured answers and the exact revisions tested. Keep proposals separate from verified results.
