# Lane MU: one track per map (DECISIONS H-101)

Owner: a Claude agent for the Hesper orchestrator. Brief: H-101, the user's music decision after the listening page
(2026-11-27). Lane files outside the project: `output/hesper_hive/MU/` (proot/, logs/, runs).

## Decision as built

| Map | Track | Before |
| --- | --- | --- |
| Kreegfall | 93012 the old Hesper's "The Crown" (old 108) | 93001 Cinder Reach |
| Vharakesh | 93012 the old "The Crown" | 93004 the storm coast, areas 93006 Hornholt and 93005 the caldera |
| D04 Spawning Pits, D06 The Gullet | 93013 the old "Kreegan" (old 104) | 93002 the hive |
| D12 The Forsaken Palace | 93014 the old "Crownspire" (old 107) | 93005 V-AU's Crown |

Kept: the cleansed theme 93011 over Kreegfall, Vharakesh and D14 once 120060 is set (whole-map rectangles, the story's
switch), and the Queen's fight 93010 in D14's arena. Every other map unchanged. 93004-93006 stay installed (unused).

## Log

- 2026-11-27 14:2x: read V-AU, AU, the old Hesper's AUDIO.md, picks and jobs; no Lua plays music (grep), no map file
  embeds a track (map_stats.txt carries it; no scene/studio yml names music), so no map rebuild or bake.
- 14:28 `level_generation/sounds/hh_h101/` (new delivery; build.py's `hh_*/install.yml` glob installs it): `make.py`
  copies each picked old master (crown v1, kreegan v2, crownspire v1 = the installed `hes_music_*.flac`), levels it
  by integrated loudness to V-AU's targets, keeps the levelled FLAC and encodes the engine's 320k LAME MP3;
  `install.yml`, `provenance.yml` (Eleven Music, the user's 2026-10-23 decision, chosen by H-101), `levels.log`.
  93012 The Crown -21.4 LUFS (master -16.0, -5.4 dB, true peak -8.9), 93013 Kreegan -16.8 (-0.7 dB), 93014
  Crownspire -16.8 (-1.5 dB). Loops: every wrap step below the track's 99th-percentile sample step, the head/tail
  quarter-second jump inside the track's own 95th percentile, the last 3 s at or above the median level (no fade-out:
  the old Kreegan take's fade was cut before its fold in October), MP3s decode to exactly the master's samples
  (gapless).
- Sources: `world/source/maps.yml` (kreegfall, vharakesh 93012; d04, d06 93013; d12 93014; the map-2 comment),
  `maps/{kreegfall,vharakesh,d04,d06,d12}/project.yml` `music:`, `world/world.yml` musicAreas (93005 and 93006 removed;
  the cleansed 93011 rectangles on Kreegfall, Vharakesh, D14 and D14's Queen arena 93010 kept). V-AU's 93004-93006
  stay in its install manifest (installed, unplayed).
- Tests: `tests/ke_vharakesh_music.yml` (93012 on the Shelf, at Hornholt before and after 120057, at the crater;
  93011 after 120060); `maps/vharakesh/tools/gen_playtests.py` (three asserts) then `route.yml` regenerated (only those
  lines differ), then `tools/gen_campaign.py` (campaign_route.yml and .map2.yml: only those lines differ; loader keys
  clean). New `tests/mu_map_music.yml`: every map's track from maps.yml, D14's arena, the cleansed theme after 120060.
- Targeted edit in V-AU's lane file: a "Done" row for 93012-93014.
- 14:32:53 `output/hesper_hive/MU/private.sh` under `world_install.lock`: build_world.py (map_stats.txt only);
  `build.py --check` listed only this lane's five files; private root `output/hesper_hive/MU/proot` (hard-linked
  worlds/hesper, the five files by copy and rename): mu_map_music and ke_vharakesh_music pass (22 and 5 music
  asserts). **Shared install 14:33:23.8-14:33:26.8** (`build.py`: map_stats.txt, world.yml, music/93012-93014.mp3);
  `build.py --check` clean after.
- Shared root (build-hesper 14:00 binary): mu_map_music, ke_vharakesh_music pass; `maps/vharakesh/route.yml` passes
  (438 steps, its three music asserts 93012; 14:44, `output/hesper_hive/MU/runs/shared/`).
- Windowed minimized loads (`run_game.sh --isolated`, build-hesper, shared root, `OPENYAMM_AUDIO_TRACE=1`, 20 s):
  Kreegfall `music-start track=93012`, Vharakesh at Hornholt (4000, 4000) 93012 with no switch, D12 93014; 0 "load
  failed", 0 Lua errors (`output/hesper_hive/MU/win_*.game.log`).
- `tools/lighting/stale_bakes.py --check --assets output/hesper_hive/root`: 13 stale, none Hesper (as before).
- Listening page (orchestrator's scratchpad `music_page/`): "Changed on 27 November" table, "In use now" with
  93012-93014, a "No longer played" rack (93004-93006), the unused old-Hesper rack down to five; previews
  `audio/now_93012|93013|93014.mp3` (128k from the levelled masters).
