# Lane V-DL: the dungeon look pass (D08-D14, kit changes into D01-D07)

Owner: a Claude agent of the Hesper program, started 2026-11-26 13:00 by the orchestrator. Work list:
`maps/LOOK_BACKLOG.md`; targets: the paint-overs `output/hesper_hive/V-DL/paintover/` and the paintings
`concept/map2/art/d*.webp`. Rules: MAP1_PLAN.md, MAP2_PLAN.md (tiling and seams, shared root, two heavy jobs per lane,
windowed load after every model install), AGENTS.md.

Work files: `output/hesper_hive/V-DL/`: `vdl_heavy.sh` (lane gate, two locks in `V-DL/locks`, then tools/slot.sh),
`chain.sh <label> <key> [nobake]` (VD3's round: gen, build/install, seams, audit, bake, tour, share, playtests; logs
in `V-DL/logs`), `playtest.sh`. Tours land in `output/hesper_hive/KD/views/<label>/<key>` (VD3's place).

## State (resume point)

16:10 **done.** All fourteen dungeons installed, baked on the final data, playtested and seam-judged (table below);
`V-DL/final_checks.sh` is the closing check (re-runnable, light).

## Final (16:00)

| Map | Last build | Playtests | Seams FAIL / unlisted (allowed ends, joins) | in_doorway | Sheet |
| --- | --- | --- | --- | --- | --- |
| D01 | vdl01-f (+ rebake vdlrb01) | 57/57 | 0 / 0 (18, 0) | 0 | - |
| D02 | vdl02-f (+ vdlrb02) | 44/44 | 0 / 0 (30, 0) | 0 | - |
| D03 | vdl03-f (+ vdlrb03) | 42/42 | 0 / 0 (198, 44) | 0 | - |
| D04 | vdl04-f (+ vdlrb04) | 60/60 | 0 / 0 (118, 0) | 3 (KD2's gallery clearances, listed before KT; unchanged) | - |
| D05 | vdl05-f (+ vdlrb05) | 79/79 + jump 71/71 | 0 / 0 (169, 0) | 3 (as D04) | - |
| D06 | vdl06-f (+ vdlrb06) | 52/52 | 0 / 0 (119, 0) | 0 | - |
| D07 | vdl07-f (+ vdlrb07) | 76/76 | 0 / 0 (64, 0) | 0 | - |
| D08 | vdl08-f2 | 65/65 | 0 / 0 (141, 8) | 0 | vdl-d08.jpg |
| D09 | vdl09-f4 | 104/104 | 0 / 0 (0, 0): no flagged end or join at all | 0 | vdl-d09.jpg |
| D10 | vdl10-f (+ vdlrb10) | 144/144 + jump 43/43 | 0 / 0 (325, 193) | 0 | vdl-d10.jpg |
| D11 | vdl11-f | 124/124 | 0 / 0 (11, 0) | 0 | vdl-d11.jpg |
| D12 | vdl12-f2 | 112/112 | 0 / 0 (60, 0) | 0 | vdl-d12.jpg |
| D13 | vdl13-f | 234/234 + exit 10/10 | 0 / 0 (224, 8) | 0 | vdl-d13.jpg |
| D14 | vdl14-f | 128/128 + queen 50/50 | 0 / 0 (268, 26) | 0 | vdl-d14.jpg |

Sheets: output/hesper_hive/review/calibration/vdl-d08.jpg ... vdl-d14.jpg (painting | paint-over | V-DL | VD3, by
`V-DL/sheets.py`). Seam close-ups: output/hesper_hive/V-DL/seams/<key>/sheet-*f-*.jpg (judge.py, one shot per allow
entry and room plus every unlisted spot): D08, D10-D14 judged by eye, nothing reads as a step or half tile; shots
that land inside a model or behind a monster were judged from their neighbours. Map 1's allowed counts are KT's
exactly (the map-1 changes are surfaces of one class: bone -> ivory, both organic), so no new ends or joins.
Actor sizes (KX's size_report.py): 0 off on D01-D14. Stale bakes: none on D01-D14 (Kreegfall, Vharakesh, cinder are
listed for decoration rows: other lanes). Headless Kreegfall load on the shared root: passes
(V-DL/playtest/kreegfall_load). Windowed loads: every final tour (minimized isolated runs), game.log 0 "load failed".
Each dungeon's tour ran on the binary current at the time (V-Q's 14:00 build, KL's 14:43 build).

## Log

- 13:05 **Curved bone decorations, no Meshy** (LOOK_BACKLOG #1C, #3, #7): `level_generation/props/hh_dungeon_vdl/`
  `scripts/make_bones.py` (Blender, V-L2's round `vlm.bone`: round tapered section, keel, dark glassy collar at the
  feet, ivory all round, 12 sides, smooth-shaded, textures embedded; ivory graded x0.82 by `scripts/darken.py`):
  `hh_vdl_rib10/14/20/28/40` (pointed arch ribs, span:rise 1.0-4.0, 360-420 tris), `hh_vdl_tusk` (curved tusk, 300),
  `hh_vdl_horn` (lyre throne horn, 300). Winding 0 inverted. Installed with tools/install_model.py --world hesper
  --root output/hesper_hive/root. Sized bindings come from the gens: `maps/vdl.py` (`rib()` fits a rib under the
  ceiling profile along its whole span, `vault_ribs()`, `flat_ribs()`, `tusk()`, `other()`; `save(key)` writes
  `needs/<key>.json`), `scripts/binding.py` writes the prop's binding.yml (refuses a model not in the root);
  chain.sh runs it before the build. Facing: a tusk at facing f curves its tip toward f + 180 (top-down capture
  output/hesper_hive/V-DL/test/orient/).
- (16:00) D09: the Roost's columns and fangs went rough basalt -> volcanic glass (basalt was 60 % of the Roost's
  walls); the grotto's columns rough basalt again (glass 56 % there). The Roost's columns still read streaked at the
  tour camera (every rock texture shows its grain on 128-wide, 1,536-high prisms): not fixed.
- Kit (signatures kept, map-1 output byte-identical: D01-D07 gen + fmt md5 unchanged): `kit.rib_vault(...,
  ribs=True)` (False: the vault without beams), surfaces `IVORY`, `VEINED`, `EMBER`; common: hh_ivory/hh_fleshvn
  ORGANIC, hh_ivory STRUCTURAL, hh_obsembr MODULE (128, 128).
- Data: `art/liquids_hesper.yml` lava_hesper_dungeon `scale: 0.4, crust: 0.45` (#6; every Hesper lava face, map 1's
  dungeons too).
- Textures (`art/tools/hh_vdl_tex.py`, keys in hh_faces.py): `hh_obsidian_ember` (hh_obsembr: obsgilt's exact lattice
  as cut channels, the straight joints a faint molten seam with a glowing class, diagonals dark), `hh_flesh_veined`
  (hh_fleshvn: the prep draft made wrap-exact by a half-shift blend at the edges, x0.9 darker, relief from
  brightness, class painted). 3x3 checks output/hesper_hive/V-DL/tex_drafts/final3x3_*.jpg. Installed in the stage,
  published (hh_faces.py); in the root at the next build.py.
- 13:13 D12 vdl12-1: ribs, thrones' tusks, bridge lava at -96 with fangs, star ring, SKIN panels out, IVORY for the
  gilt. Seams FAIL 0 (1 unlisted end: the bower's new chitin wall, ssekh west (-3584, 6036, 776), to judge),
  audit 0, playtest 112/112, windowed tour 0 "load failed".
- 13:23 D12 vdl12-2: lyre horns (the tusks had crossed between thrones), stepped lancet heads, veined cushions and
  banners, bridge ambient 26 / lava lights 760, pit railing as a beam rail (the 72-high solid parapets read as a
  wall at the tour camera), pit camera moved to the north ledge (backlog #13). Playtest 112/112. Court and bridge
  read as d12_a/d12_b; pit reads as d12_c.
- 13:38 D14 vdl14-1 (ribs, tusks, egg-sac decorations for the glow sacs, VEINED panels, CALM ceilings, crust
  bays) playtest 128/128, queen 50/50; D13 vdl13-1 (corridor ribs every 384, CALM/obsidian corridor, VEINED panels,
  vault ribs) playtest 234/234 + exit. Both seams FAIL 0 / 0 unlisted, audit 0 in_doorway, tour 0 "load failed".
  Seen: obsidian_ember read as a neon grid on D14's court floor (redrawn: ~40 % of the joints hot, dimmer); D14's
  nexus too dark and red (theme `nexus`: chitin walls, ember floor; `hh_vdl_root` twisted root trunks round its six
  pillars, Blender, 1,160 tris, bark in hh_fleshvn with three hh_molten cracks); share over 45 % in D13's vat rooms
  and lift, D14's crust rooms: themes rebalanced.
- 13:45 More decorations (Blender, installed, winding 0): `hh_vdl_crucible` / `_tip` (horned forge-iron cauldron,
  molten emissive top, D08's crucibles instead of the tipped boxes; one pours, one upright), `hh_vdl_ward_cage`
  (V-T/K6's hh_ward_cage with its base colour graded darker by `scripts/regrade.py`, gamma 1.35 x (0.66, 0.62, 0.6),
  bound with the original's collision proxy; the original untouched).
- Lava: the crust on `lava_hesper_dungeon` turned every lava fall into black cells sliding down. New liquid
  `lava_hesper_fall` (texture name hh_lavafl, no art, as hh_ichor; molten, no crust), bake.py's LAVA emitter takes it,
  kit `FALL`; `common.lava_falls` (run by common.dump before the seam pass) makes every upright lava face (walls,
  panels, bands, platform and pillar sides, level edges, theme walls) a fall. D01-D07 have no upright lava (gen + fmt
  md5 unchanged).
- Note: the liquids.yml change makes every Hesper dungeon bake stale (liquids.yml is a source of each bake), map 1's
  too; all of D01-D14 get rebaked in the final batch.
- 13:50 Orchestrator: V-Q rebuilds build-hesper (scenarios at the real regeneration rate; H-94 detonate on the
  Crucible Mother D01, the Swollen D07, the Gullet Maw D06, the Forgemaster D08, the Plague Bloat D13). A playtest
  failing on the new binary: check those first, fix the playtest, not the map.
- 13:47 D12 vdl12-r2, D08 vdl08-r2 (pre-crucible edits) playtests pass; sheets review/calibration/vdl-d12.jpg,
  vdl-d08.jpg. Kit batch for map 1 (D01-D07 rebuild with the final batch): `horn()` in hh_horn -> smooth ivory
  (#7), `rib_vault` / `dome_ribs` default surface IVORY (#1A); D01, D02, D04-D07 outputs change, D03 not.
- 13:50-14:05 round 2: D10 vdl10-r2 (iron drums, well mean 48.5 -> 36.9 vs d10_a 36; ramp ribs; crown rings,
  ember floor, darker cage) 144/144 + jump 43/43; D11 vdl11-r2 124/124; D09 vdl09-r2 104/104 (falls molten 256 wide);
  sheets review/calibration/vdl-d08..d12.jpg. Seen and queued for the final batch: D12 thrones' horns still touching
  between thrones (side 640, middle 960 now), gilt star rays, court ambient 24, bridge ambient 31 / lights 560 /
  dressed bays (chitin 60 % of the bridge walls); D08 walkway tusks as decorations, anvil panels veined/dressed;
  D10 ramp tusks short and leaning out over the well, well band 512 dressed (chitin 49 %); D11 cradle camera down the
  walkway between ranks, cradles regraded (`hh_vdl_spawn_cradle`); D09 columns and grotto walls in full-size rough
  basalt (half size read as stripes and brick); D14 crust bays dressed/crust (chitin panels on basalt made 6 ends and
  12 joins off the module).
- D11 #24: the dead-gate shots show the vortex leaf because the tour freezes the door mid-slide (tours stop timers);
  in play `evt:gate_open` opens door:hold (the playtest walks through). The dead-state shots now run
  `evt.SetDoorState(10, DoorAction.Open)` and catch the leaf half down; not a map fault.
- 14:08 final batch started: map 1 (D01-D07) on the final kit, `chain_final.sh` (as chain.sh, plus D05's jump test).
- 14:30 V-Q's lm.Part.face UV fix (a dropped repeated corner kept its UV): all ten bone props regenerated and
  diffed per triangle against the installed exports (`hh_dungeon_vdl/work/uvdiff.py`): ribs, tusk, horn, root
  unchanged (0 position, 0 UV); `hh_vdl_crucible` and `_tip` UVs changed (max 11.4: the horn collars' pictures were
  streaked, review/crucible_uvfix.png before | after). Both reinstalled (winding 0) before D08's final chain, whose
  windowed tour is their load check. hh_vdl_ward_cage / hh_vdl_spawn_cradle are regrades of Meshy GLBs (no lm).

## Open questions (options taken; cheapest to undo)

1. **Curved bone as decorations, not BLV geometry.** Ribs, tusks, horns, roots and crucibles are hh_dungeon_vdl GLB
   decorations without collision (no outline cost, curved; lit by the light grid, not the lightmap: in dim rooms they
   read darker than the walls). Undo: drop a gen's vdl calls (kit's rib_vault ribs=True brings the beams back).
2. **`kit.horn()` in hh_horn draws smooth ivory** on every map (the barber-pole tusks of #7), and rib_vault/dome_ribs
   default to ivory; map 1 rebuilt with it. Undo: the three lines in kit.py.
3. **Every upright lava face is a fall** (`common.lava_falls`, liquid hh_lavafl without crust) while pools keep the
   new crust. Undo: drop the call in common.dump and the liquid entry.
4. **Other lanes' models graded as copies** (`hh_vdl_ward_cage`, `hh_vdl_spawn_cradle`), the originals and their
   bindings untouched; D10/D11 place the copies. Undo: the decoration name in the two gens.
5. **D08's crucibles** are decorations (the tipped iron-box movers are gone; nothing referenced them); one tipped
   and pouring, the other upright without its pour (the backlog's "one pours, one waits").
6. **D12's gilt bone is ivory** palace-wide (bars, pilasters, ribs, beams); the star's rays and ring stay gilt.
7. **Not made:** `hh_lancet_lava` (D12's windows got stepped lancet heads in geometry instead; a cut-out window on
   the exact chitin crop needs the DECAL route, which keeps the whole wall's laying as written); D13's bio-forge
   crucible (its horn hammer is a mover with an idle stroke; a model in its place needs a mover that carries a
   model); D08's green arc beam (#22, engine).

## For other lanes / the orchestrator

- Outdoor bakes: my new decoration rows (hh_dungeon_vdl's bindings, indoor only, numbers 3xxx) change the root's
  decoration_data.txt and decorations.yml, which are sources of hh_kreegfall.lighting and hh_vharakesh.lighting
  (stale_bakes lists them; other lanes' rows changed them too). Kreegfall: KX's rebuild; Vharakesh: V-Q.
- The root's liquids.yml changed (lava_hesper_dungeon crust, new lava_hesper_fall): every Hesper BLV bake is stale
  until rebaked; I rebake D01-D14. Outdoor maps are not affected by liquids.yml (not in their sources).
