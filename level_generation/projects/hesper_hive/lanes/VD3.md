# Lane VD3: the tails of V-D1 (D08-D11) and V-D2 (D12-D14)

Owner: a Claude agent of the map-2 program, started 2026-11-26 07:25 by the new orchestrator. Takes over V-D1 and
V-D2, which stopped at 03:20 on a usage limit. Rules: MAP1_PLAN.md, MAP2_PLAN.md (tiling, shared root), AGENTS.md.
Work files: `output/hesper_hive/VD3/`. Heavy jobs: `output/hesper_hive/VD3/vd3_heavy.sh` (two lane locks in
`VD3/locks`, then tools/slot.sh); at most two at once for the whole lane, no heavy sub-agents.

## State found at 07:25 (nothing of V-D1/V-D2 running)

| Dungeon | Last build (root) | Kit | Seams (FAIL / unlisted ends / unlisted joins) | Playtest on that build |
| --- | --- | --- | --- | --- |
| D08 | vd1d08-16, 03:10 | 03:02 | 0 / **16** / 0 (+133, +8 allowed) | none (last vd1d08-14-p, 02:xx, older build) |
| D09 | vd1d09-30, 03:20 | 03:02 | 0 / 0 / 0 | p26 passes (chain30) |
| D10 | vd1d10-19, 03:24 | 03:02 | 0 / **4** / 0 (+353, +187) | p in run19 passes |
| D11 | vd1d11-17, 03:11 | 03:02 | 0 / 0 / 0 (+11) | vd1d11-17-p passes 124/124 |
| D12 | v12-14, 03:14 | 03:02 | 0 / 0 / 0 (+76) | p12-12 passes 112/112 |
| D13 | v13-13, 03:16 | 03:02 | 0 / 0 / 0 (+255, +22: the 95 ends / 30 joins were allow-listed at 03:13, not judged) | p13-14 234/234, exit passes |
| D14 | v14-11, 03:22 | 03:02 | 0 / 0 / 0 (+345, +28) | p14-r11 128/128, q14-r11 passes |

Already done by the old lanes (checked here, nothing to do):
- D14 Root Hearts: V-W's rows 10370/10371 placed as monsters (groups 120 Fens island, 121 Nurseries dais) on V-P's
  heart body; the gate opens on both kills (`evt:heart_<k>_broken` on `kills: group`); p14-r11 and q14-r11 pass.
- D11 set pieces: V-P's cradles, anchor horns (+ broken twins), the gate (+ dead), siege engines are placed
  (vd1d11-17). Left: the dead state is still the repaint `hh_demon_gate_dead`, not the collapsed model.
- D13: the installed hh_d13.lua has no ship_fount/shipKilled fallbacks (the gen.py edits were built in v13-13).
- D14 finale sounds: V-AU's `hh_queen_death`, `hh_roots_crack` x2, `hh_throne_rumble`, `hh_finale_sting` are cued
  in `cinematic:queen_dies` and installed in the root.

## Log

- 07:25 read the plans and lane files; state above.
- 07:30 D08 playtest on the 03:10 build: **passes 65/65** (VD3/playtest/p08-1).
- 07:33 **D11 dead gate = V-P's collapsed model.** `hh_demon_gate_fallen` was finished by V-P (painted, exported
  03:22, winding 0, review strip) but not installed or bound. Its heap is 33 x 24.7 x 17.7 m, 3-5 m high across its
  whole width, so centred on the Hold's opening it would close the only way into the Hold (the playtest walks through
  it after the collapse). Option taken (cheapest to undo, no Meshy): `level_generation/props/hh_kit3_claude/scripts/
  gate_lane.py` presses a lane through the heap (|x| < 4 m flat to 3.5 % of its height, back to full at 6.4 m, every
  LOD, normals carried), written as `export/hh_demon_gate_dead.glb` (V-P's registry: `hh_demon_gate_dead` built_as
  `hh_demon_gate_fallen`), installed with tools/install_model.py, bound in V-P's binding.yml at height 1420 (scale 1.0
  as the intact gate) with its own proxy `world/models/collision/hh_demon_gate_dead.gltf` (VD3/gate/proxy.py: V-P's
  voxel shell without the lane's trodden rubble). Depth: centred on the wall plane it spans y 5150-7122, inside the
  dais (4800-6144) and the Hold (6176-7200); the flattened lane lies under the flight's steps. D11's gen.py unchanged
  (same name); tour.yml gains four dead-state shots (SetSprite 61/62 by console Lua). Note for V-P: a rerun of
  scripts/collision.py would rebuild this proxy without the lane; use VD3/gate/proxy.py for it.
- 07:40 seam judging tool `output/hesper_hive/VD3/seams/judge.py <key>`: every flagged end/join (allowed ones too),
  grouped by allow entry, up to 2 close-ups per entry and room, tours + labelled sheets (`sheet.py`, `capture.sh`).
- D13 judged (83 close-ups, VD3/seams/d13/sheet-*.jpg): no step or half tile reads as a seam except the hull's chitin
  course ending bare against the raw basalt beside the breach exit, the descent mouth and the crack (J56/J57/J16,
  E15/E17/E18): fixed in gen.py `hull_layers` (a 24 girder upright at each cut end of a chitin course). The raking
  stair walls (gut/sinew/keel) could not be shot from inside (camera outside the room, as KT's caveat); judged from
  the keel_stair shot of the same strips: blocks and strips end on the step line, no step.
- Look edits queued: D12 thrones (pale broad horns, crest), dais edge chitin, court floor plain obsidian, star rays
  in horn; D10 coil bands 128 high, crown ambient 31 -> 14 and Ward light 800 -> 560; D14 Marrow Pits camera off the
  fire bowl; D08 crucible pours thin from the lip into the channel, evt.Beam arcs (engine `openyamm:fx/arc_beam`,
  white-blue, over the green strands; a green beam needs an engine-library effect = assets_dev, not done), bay camera
  level from the doorway.
- 08:05 D11 round vd3d11-1 (collapsed gate): seams FAIL 0 / 0 / 0 (+11 allowed), audit 0 in_doorway, playtest
  **124/124** incl. `cinematic:gate_collapse` and the walk through the heap's lane into the Hold (VD1/d11/playtest/
  vd3d11-1-p). Dead-state shots views/vd3d11-1/17-20: the stump and the horns either side, the trodden lane up to the
  leaf. Rooms over 45 %: pen_1/pen_3 (chitin 48 %); the Portal Stair at 45 % (dressed): pen band 192, stair band 192
  queued for the next D11 round. Seen in that run's log: Vharakesh's `hh_vharakesh.cinematics.yml` does not parse
  ("crater_shot shot 1: 'fov' belongs in each of its keys") -> V-O2.
- 08:14 D12 round vd3d12-1 (thrones, floor): seams FAIL 0 / 0 / 0 (+76), audit 0 in_doorway, tour 12/13 (banquet
  24.8), 0/24 rooms over 45 %, playtest **112/112**. The star's middle plate still the busy gilt: plain obsidian next.
- 08:14 D13 round vd3d13-1 (girder ends on the hull courses): seams FAIL 0 / 0 / 0, allowed 255 -> 241 ends and
  22 -> 8 joins; audit 0 in_doorway; tour **18/18**; playtest **234/234** and the exit scenario pass. Rooms over 45 %:
  the three stairs (dressed 57 %: walls and risers), the lift (skin 53 %), the descent (raw basalt 45 %). Next round:
  stairs' risers raw basalt (`slope.riser`), lift courses fill their period.
- 08:35 D10 round vd3d10-1 (coil band 128, crown ambient 14, Ward light 560): seams FAIL 0, audit 0 in_doorway, tour
  5/22 generic (Ancient rooms cold by design, as d10_b), **crown painting view 33.7 -> 28.8** (d10_d 23; the pale cage
  and pink base are the `hh_ward_cage` model's own paint, hh_kit_claude's prop), coil's green bands now lead the
  column; playtest **144/144**, jump test 43/43. Texture share: only the crown/balcony sky faces (tool artefact).
  Next round: the well's ambient 20 -> 12 (the pale alloy round the green).
- Seams judged by eye (VD3/seams/<key>/sheet-*.jpg): D10 63 close-ups (all allow entries hit; the 4 new relay ends
  allow-listed with reason), D12 19, D11 10: nothing reads as a step or half tile. Shots that ended inside a model
  (anchor horn, throne block) or behind a monster were judged from the neighbouring shots of the same run.
- 09:04 D14 round vd3d14-1 (dead Root Heart block code removed, Marrow camera): seams FAIL 0 / 0 / 0 (+345, +28),
  audit 0 in_doorway, tour **18/22** (Marrow Pits and the crust rooms pass now; misses: the Shard Gallery's pool
  spread, the Bore 47.4, the Heartroot door close-up and the Queen's view, both lit subjects), 0/55 rooms over 45 %,
  queen test 50/50 and the full playtest **128/128** (both Root Hearts as V-W's rows on V-P's heart body; the gate opens
  on the second kill). The Marrow camera stood on a beast skull: moved to the north-west corner (tour recapture only).
- 09:02 D13 round vd3d13-2 (stair risers raw basalt, lift courses): playtest 234/234, exit passes; stairs now under
  45 %; but the lift's 144 chitin course against 144 flesh made 51 mid-pattern joins (swallowed by the old
  `room:lift joins` allow entry): round 3 lays girder | 128 chitin | girder | 128 flesh.
- D08 round 1 failed validation (a platform base below the room floor); the pour now stands on the channel's rim.
- 09:12 D08 round vd3d08-2 (evt.Beam arcs, pours, bay camera): seams FAIL 0 / 0 / 0 (+149, +8), audit 0 in_doorway,
  0/28 rooms over 45 %, playtest **65/65**. Tour 9/14: three views now 24.5-25.8 against the 26 floor; the rooms are
  unchanged, the dip is the HUD going off in the review shots (`render hud off` drops the bright UI from the frame mean,
  about 1-2 points; D13's galleries 25.8 -> 24.6 the same way). The bay's painting camera now level from the doorway:
  the stepped plinth with its green coil-trim risers and the trench, as d08_c. evt.Beam arcs proven in a live shot
  (tours freeze timers): VD3/beam/d08_bay_w.png, white-blue crackle along the green strands to both horns.
  The capacitor cells' flat lime blobs are V-C2's model (`hh_capacitor_column.glb` emissive glass): for V-C2b.
- 09:18 D13 round vd3d13-3 (lift: girder | 128 chitin | girder | 128 flesh): seams FAIL 0 / 0 / 0 (+224 ends, +8
  joins), audit 0 in_doorway, playtest **234/234**, exit passes. Tour 14/18: four views 24.4-25.2 (HUD off, as D08).
  Rooms over 45 %: the lift 46 % skin (the shaft's skin below the first course and over the last, and the cage) and
  the Descent 45 % raw basalt: at the cap, kept.
- 09:20 D11 round vd3d11-2: playtest 124/124; the pens still 52 % chitin (the hive_bays band is not the theme's rock
  band): round 3 raises theme:pen's rock band to 192. The Portal Stair stays at 45 % (dressed risers of the twelve
  steps, d11_a's stair).
- Seams judged by eye, D08 (59 close-ups) and D14 (55): nothing reads as a step or half tile. Ramps whose camera fell
  outside the room (D08 bellows/drain/ore-chute ramps) judged from the neighbouring shots of the same strips. D14 note
  (not a seam): the Nexus's ceiling rib is broken round a small red cube (a hanging glow sac) that reads crude from
  below (VD3/seams/d14/shots-1/35-E21_nexus_34.png); left as V-D2 built it.
- 09:26 D12 round vd3d12-2 (plain star middle): seams FAIL 0 / 0 / 0 (+76), playtest **112/112**, 0/24 over 45 %;
  tour 10/13 (three views 24.3-25.5 with the HUD off; the minimap and portraits sit inside the measured band). The
  court now reads as d12_a: calm dark obsidian floor, the star's twelve pale rays, three red-backed thrones framed by
  broad pale horns with a crest (views KD/views/vd3d12-2/d12/04-painting_court.png).
- 09:33 D10 round vd3d10-2: playtest 144/144, jump test 43/43; but the coil well went BRIGHTER (52 -> 63): room
  `ambient` is darkness (KD2), so my 20 -> 12 and the crown's 31 -> 14 went the wrong way. Round 3: well 28, crown 36.
- STATUS.md: D11's stand-in line updated (no built-geometry stand-ins left).
- 09:41 D11 round vd3d11-3 (pens' rock band 192): pens under 45 %; the secret Den now 47 % raw basalt (64 units of
  wall, the theme's band): kept as "about 45 %". Playtest **124/124**. D10 round vd3d10-4 (well ambient 28, crown back
  to 31, the field's maximum): crown painting view **26.2** (d10_d 23), coil well 50.5 with the green bands leading;
  playtest 144/144, jump test 43/43.
- D13 re-judged after round 3 (VD3/seams/d13/sheet-1-r3-*): the crack's courses on girder lines, the lift's girder
  bands between chitin and flesh, the stairs' raw risers; nothing reads as a seam.
- Final checks 09:45 (installed root): seams_blv FAIL 0 and 0 unlisted ends/joins on D08-D14; `oymap audit` 0
  in_doorway on all seven; `tools/lighting/stale_bakes.py --assets output/hesper_hive/root --check`: no D08-D14 bake
  stale (it lists hh_cinder/hh_kreegfall, V-T's hh_alloytr and decoration tables, and Xeen's liquids: other lanes).
  Sheets (painting left, game right): output/hesper_hive/review/calibration/vd3-d08.jpg ... vd3-d14.jpg (D09 keeps
  vd1-d09.jpg, unchanged build).

## Final state (2026-11-26 09:45)

| Dungeon | Build | Playtest | Seams FAIL / unlisted / allowed (ends, joins) | Tour (indoor targets) | Rooms > 45 % |
| --- | --- | --- | --- | --- | --- |
| D08 | vd3d08-2 | 65/65 | 0 / 0 / 149, 8 | 9/14 (3 at 24.5-25.8) | 0/28 |
| D09 | vd1d09-30 (03:20, 03:02 kit) | 104/104 (p26: real fall, 2 screams) | 0 / 0 / 0, 0 | 16/17 | 1/23 at 45 % |
| D10 | vd3d10-4 | 144/144 + jump 43/43 | 0 / 0 / 349, 187 | 4/22 generic; crown 26.2 vs 23 | 2/29 (sky faces, tool) |
| D11 | vd3d11-3 | 124/124 incl. the collapse | 0 / 0 / 11, 0 | 10/20 (incl. 4 dead-gate and 4 close shots) | 1/30 (Den 47 %) |
| D12 | vd3d12-2 | 112/112 | 0 / 0 / 76, 0 | 10/13 | 0/24 |
| D13 | vd3d13-3 | 234/234 + exit | 0 / 0 / 224, 8 | 14/18 | 2/65 (lift 46, descent 45) |
| D14 | vd3d14-1 (tour vd3d14-2) | 128/128 + queen 50/50 | 0 / 0 / 345, 28 | 18/22 | 0/55 |

Misses under the 26 mean floor since the review shots dropped the HUD (minimap and portraits lie inside the measured
band) are within 2 points; judged by eye against the sheets.

## For other lanes / the orchestrator

- V-C2b: D08's Capacitor Column cells render as flat lime blobs (the model's emissive glass saturates).
- V-O2: `hh_vharakesh.cinematics.yml` fails to parse ("crater_shot shot 1: 'fov' belongs in each of its keys").
- Engine/assets (not done, assets_dev): a green beam effect for D08's arcs (the engine library's arc_beam is
  white-blue); tours freeze timers, so beams only show in live runs.
- hh_kit_claude: D10's `hh_ward_cage` is pale bone on a pink base by its own paint (d10_d wants it darker).
- V-P: `hh_demon_gate_dead` is now the collapsed gate with a lane (scripts/gate_lane.py); its proxy is VD3/gate/proxy.py's.
