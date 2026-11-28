# Lane V-AU: map-2 audio (music, ambience, creature and boss voices, event sounds)

Owner: a Claude agent of the map-2 program (MAP2_PLAN.md). Method as lane AU (lanes/AU.md): ElevenLabs SFX, Music and
TTS through `tools/run_elevenlabs.sh`, a job file per delivery, `publish.py` writes the world install manifest and
reconciles the paid calls with SPENDING.md. Delivery: `level_generation/sounds/hh_map2/` (jobs.yml, picks.yml,
install.yml, out/). build.py and build_world.py pick up every `level_generation/sounds/hh_*/install.yml`: sounds land
in `worlds/hesper/audio/hesper/<name>.wav` and `data_tables/sounds.txt`, music in `worlds/hesper/music/<track>.mp3`.

Budget: under 20,000 ElevenLabs credits for the lane (job file `budget: 20000`, the tool's own cap).

## Ids

Sounds (world range 60000-61999; map 1 holds 60000-60043 and 60100-60110):

| Ids | What |
| --- | --- |
| 60200-60219 | ambience beds (loops) |
| 60220-60299 | creature and boss sounds (family prefix + `_attack/_death/_wince/_fidget`, plus boss extras) |
| 60300-60319 | event sounds (Crown Shield, Hornholt's raze, implant evolve, crater shot, finale cues, geysers) |
| 60120-60139 | the Lantern's map-2 lines |

Music: 93004-93011 (map 1: 93001-93003).

## State

2026-11-25: started. Read MAP2_PLAN, AU, AMBIENT_SOUNDS, DECISIONS H-70..H-84, MAP2_CREATURES, V-C1, V-C2, V-W, V-D1,
V-D2, V-T, KI and the Lua. Findings that shape the lane:

- Monster sounds are per family (`sounds: <prefix>` in world/source/monsters.yml, a tier or boss may override it;
  `attack_voice` replaces the attack with a native one). Map-2 families still point at map-1 prefixes.
- Map music is per map row (maps.yml `music`) plus world.yml `musicAreas` (rectangles, outdoor and indoor). Nothing
  switches music on story state: the Crown's and Hornholt's tracks can sit on rectangles (the party only reaches the
  caldera after the shield falls), the cleansed theme needs a QBit condition (see Open items).
- Thunder is engine-side: Vharakesh's weather (`dry_lightning`, V-T) plays the engine's MM9 thunder recordings after each
  flash; the outdoor storm bed therefore carries wind and a far low rumble only, no cracks.
- The implant evolve sound is `SoundId::Chimes` in `Party::creditImplantKills` (engine); lanes/KI.md asks nothing yet.
- No Lua speaks a named Noble's line: no TTS for them until a lane adds a hook (open item).

## Done

Delivery `level_generation/sounds/hh_map2/` (`gen_jobs.py` writes jobs.yml; `publish.py` writes install.yml and the
SPENDING rows). 15,881 ElevenLabs credits (102 + 7 paid requests).

| Kind | Made (ids) |
| --- | --- |
| Music | 93004 the storm coast (Vharakesh), 93005 the Crown (caldera area; also D12), 93006 Hornholt's battle (area until razed), 93007 the Hellforge, 93008 the Hive-Ship, 93009 the Brood Throne, 93010 the Queen's fight (D14 arena area), 93011 the cleansed theme (both outdoor maps and D14 once 120060 is set). Levels as map 1 by integrated loudness: outdoor -21.4 LUFS, dungeons -16.8, battles -16.0 (`output/hesper_hive/V-AU/levels.log`) |
| Music, H-101 (lane MU, 2026-11-27) | 93012 the old Hesper's "The Crown" (Kreegfall, Vharakesh; -21.4 LUFS), 93013 the old "Kreegan" (D04, D06; -16.8), 93014 the old "Crownspire" (D12; -16.8): Eleven Music takes of design/kreegan_world (the user's 2026-10-23 decision), levelled and installed from `level_generation/sounds/hh_h101/` (make.py, provenance.yml, levels.log; lanes/MU.md). The caldera (93005) and Hornholt (93006) areas are gone; 93004-93006 stay installed, unplayed |
| Ambience (60200-60208) | hh_amb_storm, hh_amb_thunder, hh_amb_geyser, hh_amb_lavafall, hh_amb_forge, hh_amb_hiveship, hh_amb_heartbeat, hh_amb_cleansed, hh_amb_capacitor (15 s loops at -23 dB RMS as map 1's) |
| Creatures (60220-60273) | hh_queen_* + hh_queen_shriek; hh_eggsac_*; hh_wyrm_*; hh_matriarch_* + scream, land, breath; hh_lancer_*; hh_harrower_*; hh_noble_* + hh_noble_blink; hh_turret_*, hh_cannon_attack/death, hh_lturret_*, hh_capacitor_*, hh_conduit_*, hh_arc_heal; aliases 60270-60273 (cannon wince/fidget = turret's, pylon attack = its fidget) |
| Events (60300-60307) | hh_crown_break, hh_hornholt_raze, hh_implant_evolve, hh_crater_shot, hh_finale_sting, hh_roots_crack, hh_throne_rumble, hh_geyser_burst |
| Lantern (60120-60130) | Vharakesh arrival and ten map-2 directive lines (map 1's Lantern voice and treatment) |

Thunder: the weather's (engine, MM9 recordings, after each dry-lightning flash) plays on Vharakesh; the storm bed has
no cracks. D10's indoor bed `hh_amb_thunder` carries its own.

Checks (build-hesper 21:25 binary):
- private root `output/hesper_hive/V-AU/proot` (hard links + the new world.yml), headless `audio_check`: passed;
  music per map 93001/93007/93002/93003/93005/93008/93009 on Kreegfall, D08, D09, D10, D12, D13, D14; Kreegfall's bed
  `hh_amb_cinder`, and `hh_amb_cleansed` after QBit 120060 (story ambience resolved at map load). Then the new
  world.yml went into world/ and the root; Kreegfall loads headless on the shared root.
- minimized desktop runs (`run_game.sh --isolated`, build-hesper, `OPENYAMM_AUDIO_TRACE=1`, logs in
  `output/hesper_hive/V-AU/desk/`): every one of the 78 files (82 names) loaded and played by name through a menu-input
  tour of `lua evt.PlaySoundName(...)` lines (`sounds.tour.yml`, `rest.tour.yml`); D14 at the arena switched
  93009 -> 93010 (the music area). The cleansed area (Kreegfall + 120060) was not seen switching on the desktop: setting
  120060 opens the world's completion certificate, which holds world frames; headless showed the cleansed bed.

## Changes in other lanes' files (targeted edits, logged here)

- **V-W `world/source/monsters.yml`** (sound rows): Lancers `sounds: hh_lancer`, Harrowers `hh_harrower`, Nobles
  `hh_noble` (their family `attack_voice` lines removed: each has its own attack now; map 1's castes keep theirs), every
  Noble `blink` with `sound: hh_noble_blink`; war machines A `hh_turret`, B `hh_lturret`, D `hh_cannon` (the Bulwark keeps
  `hh_machine`); conduits A `hh_capacitor`, B `hh_conduit`; Hellwyrms `hh_wyrm`, the Matriarch `hh_matriarch`; the Queen
  `hh_queen`; eggs tier B (Queen's Egg Sac) `hh_eggsac`. Map 1's rows unchanged.
- **V-W `world/source/maps.yml`** music: Vharakesh 93004, D08 93007, D12 93005, D13 93008, D14 93009 (D09-D11 keep
  map 1's 93002/93003).
- **V-W `world/source/directives.yml`**: `sound: hh_lantern_*` on gapfort, forge, matriarch, ward3, crown, gate, court,
  hornholt, ship, brood (the Lantern voices those lines as on map 1).
- **V-W `world/events/common/hesper_crown.lua`**: the Vharakesh arrival line voiced (`hh_lantern_vharakesh`);
  `hh_geyser_burst` at each geyser; `hh_crown_break` in `Hesper.AFTER.crown` (on any map: the last ward may fall in
  D10); `hh_hornholt_raze` in `AFTER.hornholt`; `hh_arc_heal` at the Forgemaster on each heal; `hh_matriarch_scream`.
- **V-W `world/behaviors/`**: `cinder_matriarch.lua` land (`hh_matriarch_land` on the perform) and breath
  (`hh_matriarch_breath` under the glow); `hive_queen.lua` `hh_queen_shriek` on sight, each 25 s scream and both phases.
- **W `world/world.yml`**: `ambience` story choices and `musicAreas`. **Held back** (the incident below): the blocks wait in `level_generation/sounds/hh_map2/world_yml_story_audio.yml`; world.yml keeps the plain form until they are installed after a headless load on the new build-hesper binary.
- **V-D1 `maps/d08|d09|d10/gen.py`**, **V-D2 `maps/d13|d14/gen.py`**: placed beds `hh_amb_forge` (D08 anvil),
  `hh_amb_lavafall` (D09 falls), `hh_amb_thunder` (D10 hatch, the TODO), `hh_amb_hiveship` (D13 reactor),
  `hh_amb_heartbeat` (D14 throne); D14 `queen_dies` cues `hh_queen_death`, `hh_roots_crack` x2, `hh_throne_rumble`,
  `hh_finale_sting` (the TODO). Takes effect on each dungeon's next gen + build (not rebuilt by V-AU).
- **Engine (opt-in, other worlds unchanged)**: world.yml `ambience` values may be a list of `{sound, qbit,
  until_qbit}` (the first that holds when the map loads; a plain name as before) and `musicAreas` entries take optional
  `qbit` / `until_qbit` (looked up only for a rectangle that holds the party). `game/content/ContentManifest.{h,cpp}`,
  `GameApplication::startMapAmbienceAndMusic` / `updateMusicArea`, test "content manifests parse story ambience choices
  and QBit-gated music areas" in `tests/ContentManifestTests.cpp`.

## Open items

- **Vharakesh is not built** (V-O): its base music, bed and musicAreas rectangles are in, from the design's cells;
  V-O to check the rectangles against the built Crown and Hornholt, place `hh_amb_geyser` (geyser field),
  `hh_amb_lavafall` (the Sulphur Scarp's falls) as scene sounds, and use `hh_crater_shot` in the 8 s crater shot.
- **Implant evolve** (KI/engine): `Party::creditImplantKills` plays `SoundId::Chimes`; `hh_implant_evolve` (60302) is
  installed but needs a named-sound path (for example a world.yml field) to replace it.
- **Named Nobles' lines:** no Lua speaks them, so no TTS was made. The old Hesper casting (design/kreegan_world/audio/
  BOSS_LINES.md: designed voices for Mraal, the Hierarch and others) is ready if a lane adds sight hooks.
- **Dungeon gen.py edits** (D08-D10, D13, D14) take effect on each dungeon's next gen + build by V-D1/V-D2.
- Music areas switch in the frame loop, not in headless runs. The Queen's arena switch is checked on the desktop;
  Hornholt and the Crown wait for Vharakesh; the cleansed theme after the certificate is not yet seen in a run.
- `build/game/openyamm` (the user's build, 16:10) lacks the engine change: Hesper runs must use build-hesper.

## Log

- 2026-11-25: lane file.
- 2026-11-25 ~21:20: jobs.yml (86 jobs) generated: 102 paid requests, 15,794 credits; 7 weak one-shots retaken
  (+87): **15,881 credits** in all (SPENDING.md rows `V-AU`). Processed; music levelled to map 1 by integrated loudness
  (output/hesper_hive/V-AU/levels.log).
- 2026-11-25 ~21:23, **incident**: world.yml's new `ambience` list form was installed into the root (build.py) before
  build-hesper had the engine change; the old binary failed "bad conversion" on world.yml line 25 and every Hesper
  map load failed until it was reverted (plain form in world/world.yml and the root, build.py). Rule kept from now on:
  install data only after the binary that reads it is built and has loaded a map headless with it.
- 2026-11-25 21:25: build-hesper rebuilt with the engine change (openyamm, openyamm_unit_tests; build log
  output/hesper_hive/V-AU/build.log); `openyamm_unit_tests --test-case='*content manifests*'` 9/9 pass, the new case
  included.
