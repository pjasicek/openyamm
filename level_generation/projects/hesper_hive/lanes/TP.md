# TP

Lane TP of the Hesper program (2026-11-27, session openyamm-b4): the user's two Town Portal bugs after lane ES's Web
of Worlds button. The user's screenshots: `lanes/TP/user_tp_no_tabs.png`, `lanes/TP/user_web_title.png`. Lane files
outside the project: `output/hesper_hive/TP/` (bin/, logs/, tours/, captures/, runs/, release/, review/, scripts).
Review page: `output/hesper_hive/TP/review/index.html`.

## Bug 2: no continent tabs ("the options to tp to xeen/mm6-mm9 ... on lower left")

- **Cause: the user's binary and the data did not match.** The user runs `./build/game/openyamm` (built 2026-11-26
  19:59) on assets_dev. That binary draws the continent row with a planet world mounted from
  `TownPortalCompactButton1..6`; lane ES's `town_portal.yml` (15:11 in assets_dev, which the shared root also links)
  removed those elements and the binary that reads `TownPortalContinentButton1..6` for every case went only into
  build-hesper. Hesper is in assets_dev since lane HR (17:07), so the planet is mounted in the user's game too: no
  tabs. Not the window size, ruleset, QBits or save.
- Reproduced on assets_dev at 1205x910, MM6 new game: the 19:59 binary (`TP/bin/openyamm.user_old`) draws no tabs,
  build-hesper's binary (`TP/bin/openyamm.hesper_2141`) draws all six (`TP/captures/repro_old_1205`,
  `repro_es_1205`).
- **Fix: rebuild `build/`** (no code change needed for the tabs). The rebuilt binary draws the tabs at every window
  size, MM6/MM7/MM8/Xeen starts, Standard and MAW, Web locked and unlocked.

## Bug 1: the two "Web of Worlds" plates

- **Title plate** (`GameplayWebOfWorlds.cpp`, `renderTitlePlate`): the plate was 31 units tall in the full panel frame,
  whose corners are 31 units (visible border about 10 units each side), so 20-unit text ran over the frame and the
  corner ornaments. Now: the same frame art at half the border (as the solo HUD plates, `renderPanel` border 0.5),
  page y 12 to 45 (above the chart, left of the panel's top at 48), text 18 units centred on the drawn line height,
  plate width = text + 17 units each side (clear of the corner ornaments); a title wider than 566 units would shrink.
- **Web button** (`renderTab`): the label was centred on the whole 106-unit button (`pad_x: 4`), so it ran into the
  art's right rivet (column 136 of 150). Now the label is centred between the glyph (17) and the rivet (2 units
  clear), at the layout's scale 0.375 or smaller where a language's name is longer. Button size, art and position
  unchanged. `town_portal.yml`: `pad_x: 4` removed (the code places the label), the note says so.
- Checked in en, de ("Netz der Welten"), cs, fr ("Toile des mondes", the longest real one), es, pl, ru, zh-cn and
  qps, and at 1024x768, 1205x910, 1280x720, 1920x1080, 2000x900.
- Not changed (seen while checking): under qps the continent tabs' labels also reach their rivets
  ("[Antagarich···]"); real languages fit.

## Log

- 21:23-21:30 `build/` rebuilt (`flock level_generation/projects/mm9r_common/locks/cmake_build.lock tools/heavy.sh 24
  cmake --build build --target openyamm openyamm_unit_tests openyamm_runtime_tests -j16`, 7 min, wide rebuild from
  other sessions' headers). The binary now has every engine change in the working tree, IL's `evt.AddMonsterLoot`
  included (the 19:59 binary lacked it). Copy: `TP/bin/openyamm.new`.
- Captures with the new binary on assets_dev (`TP/tour.sh`, `TP/tour.py`; tours in `TP/tours/`): after_<size> for
  1024x768, 1205x910, 1280x720, 1920x1080, 2000x900 (locked, unlocked, hovered, the six pages, the chart);
  lang_<id> at 1205x910 (and de at 1024x768); world_mm7, world_mm8, world_xeen; maw_mm6, maw_xeen. Tabs in every one;
  the Web button only when unlocked.
- Tests (new binary): unit 3285/3286 (the one failure, "mm6 remaining mmmerge delta overlays port map event fixes",
  is the known one from another session's uncommitted MM6 map Lua, as in lane IL), runtime 130/130, release 16/16
  (`TP/release.sh`), parity 24/27 identical, the 3 differing the known Xeen inn drift (`TP/parity.sh`; party_mm7 hit
  the 25 s limit under load once, rerun at 40 s identical), `rulesets/maw_solo_town_portal_scroll`,
  `mm9/mm9_no_teleport_maps` and Hesper's `web_of_worlds` pass (`TP/run.sh`).
- **21:51:20 shared install** (`TP/install_shared.sh`, world_install.lock then locks/build.lock; checks first that
  build-hesper's binary and assets_dev's `town_portal.yml` equal the lane's snapshots): binary
  `TP/bin/openyamm.new` into build-hesper (copy and rename), `town_portal.yml` (copy and rename, 0644), within
  0.05 s. After, on the shared root with build-hesper's binary: web_of_worlds and mg_implant_drops pass; build/'s
  binary on assets_dev: tabs and both plates as above (`TP/captures/after_install_user_binary`).
- **For HR:** build-hesper's binary is now the build/ binary of 21:30 (same Release configuration); HR's own
  `HR/build.sh` rebuild from the tree gives the same source. Rerun the final checks after this install.
- Review page: `output/hesper_hive/TP/review/index.html` (JPEG copies; PNGs in `TP/captures/`).
