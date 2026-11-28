# Lane BT: MM6 Hive buttons for every switch, gate texts that point the way (2026-11-27)

The user, in D07's Chapel of the Lever looking at the Sternum Gate's lever: "rather use the "buttons" from "The Hive"
mm6, i can see this for shit here." Before that they were stuck at the Sternum Gate (lever too hard to see, locked text
"A gate of fused ribs. Something lifts it from elsewhere." gave no clue). Folded in by the orchestrator: D07's Ward
cage blocking the Ossuary Tyrant ("this prop blocks the boss ... suspend it"), D03's armoury locker giving out a
Blaster Shotgun (H-105).

Work folder `output/hesper_hive/BT/` (stage_cycle.sh, tools/, logs/, builds/, the staged root `stage/`, captures
`before/`, `after/`, the MM6 Hive's `hive_mm6/`, review page `review/index.html`).

## MM6's Hive button

`hive.blv` (MM6 world): five "Switch" events (16, 31, 34, 36, 50). Event 36 is the Hive's wall button
(`oymap things`: kind button, sector 50): a block 32 x 32 standing 10 out of the wall, `hvtrim1` on its face (the
purple X stud) and `HVWL3` on its sides (veined flesh), pushed in when used (door 41). No light of its own; it reads
because its cool purple stands off the red flesh round it. Captured in game: `hive_mm6/pictures/19-button-e36-*.png`.

## What changed

- **Art** (`art/tools/hh_tex.py hive_button`): the MM6 x4 masters `level_generation/textures_x4/masters/mm6/
  hvtrim1.png` and `hvwl3.png` as `hh_hive_button` / `hh_hive_button_side`, published by `hh_faces.py` as `hh_hvbtn`
  (32 x 32) and `hh_hvbtns` (64 x 64): x4 BC7, x2 PNG, relief from the master's brightness; the face's four quadrants
  are class `glowing` (the dark X grooves `polished_stone`), so the button is lit; the sides `painted` (wet flesh).
  Delivered the way Hesper's other faces are (art/textures/source -> stage -> work/runtime -> build.py's package
  sync); `maps/bake.py` copies the masters into `assets_source/worlds/hesper/textures_x4`.
- **Maps** (`maps/common.py` `hive_button()`, `button_light()`): every physical switch is `kind: button`, 48 x 48
  (half again MM6's 32), 16 deep, at the old lever's height, with a violet light (radius 260) 48 in front of it.
  D02 cage switch (moved off a chitin panel to the bare wall beside it), D07 Sternum Gate, D11 north-west and
  north-east anchors, D12 both court bolts, D13 Sinew Lift (Brood Pit and Lancer Barracks). Titles: Button, Cage
  button, Bolt button, Lift button. D02's scripted text: "Vharg slams the cage button."
- **Locked texts** (generators, so they reach the language template): D07 Sternum Gate, D11 both rib gates, D12 Great
  Doors, D13 lift iris, throne irises, reactor root, D06 nerve sphincters, D10 bulkhead, D14 root gate.
  D06, D10 and D14 changed only these texts: their built Lua differs from the installed by those lines alone, so only
  their Lua is installed (their BLVs, bakes and door drift stay as they are).
- **D07 Ward cage**: hangs over the Heart (`height: 400`, `hangs: true`): its bottom is above the party's heads and
  the Heart's top (384), so the south ledge sees and shoots the Tyrant under it; the Heart stays in melee reach in
  the beam.
- **D03 armoury** (H-105): the weapon locker is `chest:rack` (title Cabinet) with one Blaster Shotgun (11201).
  Guide: `tools/hesper_site` lists fixed chest items as an item's source; the Derelict's tips name the cabinet.

## Log

- 21:3x Hive capture (`hive_mm6/`), before shots of every switch (`before/`), texture import, generator edits under
  each map's lock.
- 21:5x stage built (`stage_cycle.sh build d07 d02 d03 d11 d12 d13`, `lua d06 d10 d14`); bakes started.
- (from TY, 22:3x) TY edits D07 sources: objects.yml `destructible:heart2` gets `title`, `description`,
  `wards: {group: 71}`; wiring.yml Pelvis plate text gains "While it beats, nothing can harm him." These need TY's
  oymap (build-hesper, built 22:3x) and TY's game binary (the scene parser reads `title`/`ward_link`): an older binary
  rejects the scene. D07 needs no geometry from TY (the Gloamers' stairs were an engine path-planner bug). See
  MAP_OWNERS.md; TY marks D07 done there.
- (from TY, 22:4x) D10: the Ward Heart III `title`/`wards` you carried into d10/gen.py land in hh_d10.scene.yml (the
  destructible's `title`, `description`, `ward_link`), so D10 needs its scene installed, not only its Lua; and only
  after TY's game binary is installed (an older binary rejects `ward_link`). D07: TY's gen.py edit applies itself when
  your bake frees hh_d07 (output/hesper_hive/TY/d07_gen_edit.py); same binary rule.
- 22:0x orchestrator: map owners (MAP_OWNERS.md): BT builds D02, D03, D06, D07, D10, D11, D13; SP builds D12 and D14
  with BT's source edits (buttons + Great Doors text on D12, root gate text on D14). TY's Ward Heart edits were in the
  generated objects.yml/wiring.yml: BT carried D10's into `maps/d10/gen.py` (regeneration reproduces TY's files);
  TY put D07's into `maps/d07/gen.py`. D07 and D10 install after TY's "binary installed".
- Findings while capturing: D11's two levers stood at y 5136 behind a basalt pier 119 x 48 (invisible from anywhere):
  the buttons moved to the flesh panel south of the pier, beside the rib gate (along 0.0997 / 0.9003, height 200).
  D02's button sits between a chitin panel and a bone rib (a Hive button on the chitin X panel would vanish).
  D03's cabinet had 3 random level-1 rolls by default (`random_items` defaults to 3): now `random_items: 0`, only the
  shotgun (the directive's Blaster still goes on the cursor, as before). The chest refills with the map's 672 days, as
  D08's Blaster Cannon chest does.
- Stage seams (`tests/seams_blv.py --file`): FAIL 0 on D02, D03, D07, D11, D12, D13 (installed: also 0). `oymap audit
  --reach --solve` stage vs installed: same or fewer findings on every map (D07 13 vs 19, D12 85 vs 89).
- Playtests on the stage (`lanes/ES/hesper_suite.sh`, ES/BT_lua): D06 and D10 pass.
- 22:4x final D07 and D10 builds with TY's Ward Heart edits (oymap 22:01:48, which writes `ward_link`); re-bakes of
  D03, D07, D10, D11 (D11 rebuilt for the moved buttons). Stage `stale_bakes.py --check`: 0 stale.
- Door checks (`oymap audit --reach --solve`, stage vs installed): the same door counts and the same sectors reached
  on foot (doors as they start, and every door out of the way) on D02, D03, D07, D10, D11, D12, D13; faces fewer
  (today's oymap). Seams FAIL 0 on all seven.
- New test `tests/bt_tyrant_reach.yml`: Ward II broken, the party at the user's spot on the Pelvis's south ledge fires
  a Blaster Rifle at the Ossuary Tyrant and hits him (2950 -> 2263), then inside his leash he comes for the party.
  Stage: passes. Installed (cage on the dais): fails, the Tyrant never detects the party from the ledge.
- `tests/chest_models.yml`: D03's medbay Breach Cache is decoration 6 now (the cabinet took number 7).
- Stage suite (ES/BT_suite, build-hesper binary 22:29 = TY's): every BT map's playtest passes (D02, D03 with the
  shotgun check, D06, D07, D10, D11, D12, D13; D14 earlier). Failures not BT's: D05-linked (vw_bosses, slice_route,
  d05_playtest, campaign step 317 in D05: TY's binary refuses no damage until TY's D05 data is installed), D04 and
  st_stairs (the stage snapshot predates SP's/ST's Kreegfall and D04), actor_prop_overlap (SP's audit, Vharakesh).
- Captures: `before/`, `after/` (menu tours `tools/menu_tours.py`, `tools/shoot_menu.sh`); review page
  `review/index.html` (`tools/review.py`).
- 23:16 installed (`install.sh`, world_install.lock + map locks): D02, D03, D06 (Lua), D11, D13 with their bakes, and
  the nine texture files (hh_hvbtn/hh_hvbtns x4, x2, relief maps; glow_hesper.txt; `.package_files` updated). SP had
  not installed them yet.
- 23:27 installed D07 and D10 (TY's binary in at 23:21; a private rebuild from the current sources matched the staged
  BLV, scene and Lua byte for byte). `stale_bakes.py --check` on assets_dev: 0 stale. Windowed loads (assets_dev):
  D02, D03, D06, D11, D13 0 load failures.
- Baseline on assets_dev with TY's binary (ES/BT_baseline): vw_bosses, d05_playtest, mk_entrance_markers, st_stairs,
  d04_playtest, slice_route all pass (the stage failures were snapshot/binary skew). Stage reruns (ES/BT_fix):
  chest_models, d03_playtest, bt_tyrant_reach pass.
- Guide (`tools/hesper_site`, built, not deployed): D03's "Cabinet" point lists the Blaster Shotgun alone, the
  shotgun's item card says "The Derelict (Cabinet)" (and the cannon's names its D08 chest), the walkthrough says
  button for every former lever, legend "Button / switch". A chest of fixed items alone (level 0) shows no rolls.
- 23:4x on assets_dev with TY's binary (ES/BT_dev): D02, D03, D06, D07, D10, D11, D13 playtests, bt_tyrant_reach,
  ty_ward_bosses, chest_models, decoration_collision, k10_dungeon_clicks pass; stuck-actor audit 0 findings on BT's
  maps. Windowed loads D07, D10: 0 load failures. Both campaign routes running on assets_dev.
- 00:2x both campaign routes on assets_dev pass (build-hesper binary 23:21): full (V-Q/campaign/full.1795818665.log,
  2128 steps) and map2 (map2.1795820733.log, 1376 steps). BT done.
