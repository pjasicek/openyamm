# HF: two guide-lane findings (lanes/HG.md "Requests")

Lane HF for the Hesper orchestrator, 2026-11-27. Hesper data and Lua only (lane ES owns the engine and shields.yml).

## Findings

1. **D05's Brood Mother took D04's boss.** Confirmed: `directives.yml` `clutch` had `when: {killed: [brood_mother]}`
   with no map, `hesper_common.lua` `bossKilled` completed it on any map, and `Hesper.keepDead` hid row 10089 on every
   map once 120008 was set. D05's `wings.py` places `HH Brood Mother` (the boss row 10089, group 60) in the Brood Court.
   Scenario: the new D05 prelude of `tests/ki3_implant_sources.yml` on the old shared root fails at step 11
   (`qbit_clear[120008]`/`[120034]` actual true).
2. **Stale Lantern line.** `ruins` promised "Grandmaster grafts are within reach". No other implant mastery wording in
   the Hesper Lua or data (searched world/events, world/source, world/data_tables, maps/*; the H-91 comments and the
   Ember Lattice's removed "Master line" notes are history comments). `concept/map2/design.py` keeps a
   "Grandmaster-grade relic" concept note (design history, not shown in game; left).

## Changes

- `world/source/directives.yml` `clutch`: `when: {killed: [brood_mother], map: hh_d04.blv}`; comment. `ruins`
  lantern: "The Warden's core is cold. The Archive spire's vault is open, and a graft waits inside."
- `world/events/common/hesper_common.lua`: `bossKilled` and `Hesper.keepDead` honour a killed Directive's
  `when.map_name` (absent: any map, as before). build_world.py already resolved `map` to `map_name`; no tool change.
- `world/events/common/hesper_data.lua` regenerated (`build_world.py`; 1 file changed).
- `tests/ki3_implant_sources.yml`: on hh_d05 first, D05's placed Brood Mother and two spawned die: 120008/120034
  clear, no Chitin Graft; then set_pose to hh_d04, D04's Brood Mother stands in group 40 (not retired), and the old
  sequence runs there (three Brood Mothers, one graft).
- `tests/directives_stub.lua`: stub `GetMapActorMonsterId` (it crashed in keepDead before this lane), D05 kill pays
  nothing, "Spawning Pits" kill completes. Its other four FAILs are older (map-2 Directives the stub never learned).
- Guide `tools/hesper_site/story/main.yml`: the D05 tip and the D04 tip no longer say D05's Mother completes it.

Not done (a call for the orchestrator): D05's plan (`maps/d05/PLAN.md` rooms 59 and 61) asks for "HH Brood D", the
lesser "Brood Mother" row 10083, in the Brood Court; `wings.py` places the boss row 10089. Placing 10083 there would be
the cleaner design (no boss name or boss credit twice) but needs a D05 map rebuild; left as is.

## H-102: relics off (second task, orchestrator 2026-11-27)

- `world/source/directives.yml`: no Directive or kill entry gives 11101-11113 (Collar of Three-Jaws, Pyre Crown,
  Ashjaw's Fang, Forgemaster's Maul, Matriarch's Heartscale, Storm Coil, Gatekeeper's Gorget, Ssekh's Fang, Mraal's
  Cleaver, Xith's Storm Rifle, Hierarch's Regalia, the Queen's Eye, Vreth's Hookblade). Implants, experience, QBits and
  once-bits (120080 included) kept; the High Pyre's and Ssekh's entries keep only their bits. Pre-H-102 copy:
  `output/hesper_hive/HF/directives.pre_h102.yml`. Lantern: the High Pyre "The High Pyre is ash." (was "... Take his
  crown."), the Conductor "His halls have gone quiet." (was "His coil is still warm."). No Lua GiveItem or scene/chest
  placement of a relic existed (grep of world/, maps/ and the installed scenes). Item rows, icons, doll/grip data and
  the MAW artifact rows stay; all 13 carry NoRandom|NoShop, none in random_items.txt, MAW rows drop 0.
- The High Pyre's voice line: `level_generation/sounds/hh_slice1/install.yml` now installs
  `out/hh_lantern_high_pyre/hh_lantern_high_pyre_h102.wav` (the first sentence, trimmed at the 1.15-1.42 s pause with a
  0.12 s fade); the full line stays beside it for when the relics return.
- Tests: `ki3_implant_sources` (no relic after any boss; the High Pyre's line once, not on a refill; the Forge replay
  gives two items), `vw_bosses` (no Storm Coil), `maps/d02/playtest.yml` (no Collar), `maps/d05/playtest.yml` (120080
  set, no Crown), `tests/slice_route.yml` (no relics among the expected items); `tools/gen_campaign.py` rerun
  (campaign_route.yml picks up the D02/D05 changes; map2 unchanged).
- Guide: the "Relics of Hesper" items category and note gone (build_items drops Artifact/Relic rows), relic rewards
  out of story/main.yml and story/side.yml, the Systems page line, "Bosses and grafts" group; boss "Drops" -> "Pays"
  (implants and the Custodian's rifle). Shared app.js: the Items home card omits "0 artifacts and relics". Removed the
  implant/drop table code the new Implants page made unused.
- V-LS: `tools/loot_stats.py` tables without relics, 400 campaigns rerun, `write_report.py` note, README headline
  and an H-102 paragraph: scripted artifacts 0 everywhere; items Standard 964 -> 951, MAW 1,432 -> 1,419, Nightmare
  1,348 -> 1,335; MAW's own random artifacts 4.3-4.8 unchanged and none of them a Hesper relic. `*.pre_h102.*` kept.

## H-103: Kreegan guns recover like the Blaster Rifle (third task)

- `world/source/items.yml`: Blaster Shotgun 11201 `Recovery35` -> `Recovery30`, Blaster Cannon 11202 `Recovery50` ->
  `Recovery30` (EnergyGun's flag replaces ScatterBlaster's +20, so the shotgun is exactly 30); comments and both notes
  rewritten (no "recharge between volleys", no "long breath"). DECISIONS.md row H-103. No test asserted the ticks;
  `tests/kl_blaster_cannon.yml`'s header comment said Recovery60, now Recovery30.

## Log

- Private roots: `output/hesper_hive/HF/proot` (Brood Mother + Lantern), `proot2` (+ H-102), `proot3` (+ H-103, on
  the root after lane ES's 16:14 install: its binary, town_portal.yml, shields.yml). Runners: `lanes/HF/run.sh`,
  `hesper_suite.sh`, `route.sh`.
- Brood Mother: the new ki3 D05 prelude fails on the old shared root (step 11, 120008 set by D05's kill) and passes on
  proot. Stub `tests/directives_stub.lua`: the new checks pass.
- Suites: proot 66/70 (es_shield_no_flinch and web_of_worlds/slice_route were lane ES's pending binary; d12 walk stuck
  once, passes on rerun and on the shared root); proot2 67/70 (the same three, run before ES's install); tests/*.yml
  on proot3 with ES's binary 47/48, `es_shield_no_flinch` failed once on a party_attack hit rate (0.25) and passed on
  rerun. ki3_implant_sources, vw_bosses, d02/d05 playtests pass with H-102.
- Campaign route (full, proot3, `V-Q/campaign/full.1795792846.log`): every step to 2112/2122 passes, D05's Brood Court
  before the Spawning Pits included; it fails at 2113, the Gate Mesa rest at the very end (Miranda 3 SP). Not this
  lane's: the party is already Dead/Unconscious/Paralyzed/Insane (immortal shortcut) before D14
  (`HF/route_tail_probe.yml` from the run's vo_before_d14 save fails the same on the shared root), and the proot-only
  map2 run from 2026-11-26's checkpoint (old binary, no H-102) fails at the same rest. Last full pass: 2026-11-26
  17:01. For the orchestrator: find which map-2 change leaves the party dead before D14.
- **16:51:41 shared install** (`output/hesper_hive/HF/install.sh` under `world_install.lock`): hesper_common.lua,
  hesper_data.lua, data_tables/items.txt, audio/hesper/hh_lantern_high_pyre.wav (copy and rename). After: shared root
  equals proot3, `build.py --check` clean; Kreegfall load and ki3_implant_sources pass on the shared root.
- Guide rebuilt (`build_site.py --skip-images`, `oy_guide/build.py`, no deploy); story's two "The Archive vault L6"
  map refs renamed to "The Archive vault" (the point lost its L6). Headless Chrome (scratch CDP check): 16 Hesper routes
  at 1400 and 390 px, no console errors, no page overflow, no "relic" text; the combined guide's MM7/MM8/MM9/Xeen
  homes load without errors and keep their artifact counts.

## Implants page (sub-lane)

2026-11-27. The guide's Implants page now carries its content in pictures (user: "more love, better visuals").
- `tools/hesper_site/implants_page.py` (new): pages.yml `visual:` names become a section's `html`: the in-game
  Implants view (crop of the 2026-11-26 KI2 capture, kept in `tools/hesper_site/implants/`) with numbered sockets
  and a socket list with icons; the two stages with 250 / 750 kills on one scale, the kill rules as chips, the
  in-game inspect window (Kreegan Heart, 100 / 250); 13 cards by socket (master icons, item text, I and II bars on
  one scale from no skill to skill 50, quest + map point + level, random-drop odds 1 in 6 x socket size); the
  Adrenaline Gland's costs against speed for Standard and MAW I/II at skill 50; the drop chance chart (one row per
  caste with its Vharakesh kin, 1 % at level 45 + 0.03 %/level, x0.25 after 30). Numbers from implants.txt,
  HesperData and the MAW balance file; it checks its links and wording. No relic mentions.
- Hooks: build_site.py `import implants_page` and three lines in `build_pages`; pages.yml implants entry rewritten
  (shorter text, the two tables dropped: `implant_table`/`drop_table` are now unused); app.js `pageDoc` renders a
  section's `html` (one expression); style.css gains an `.imp`-only block. README updated.
- Checks: build passes; headless Chrome (CDP) 1400 and 390 px, light and dark: no console lines, no page overflow,
  no broken images. Composite: MM6/MM7/MM8/MM9/Xeen, 7 routes each, DOMs identical with and without the change
  (35/35). Screenshots: `output/hesper_site_work/implants_page.png`, `implants_page_phone.png`. No deploy.
