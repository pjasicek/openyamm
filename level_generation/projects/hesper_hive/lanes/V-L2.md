# Lane V-L2: Vharakesh landmark shapes (rework of V-L's generators)

Owner: a Claude agent (orchestrator: claude2d session, 2026-11-26). Scope: the shapes of Vharakesh's landmark BModels
(hh_vharakesh.odm) in V-L's generators `maps/vharakesh/landmarks/` (vlm.py, models/*.py), their export, and while no
outdoor lane runs, the Vharakesh rebuild, bake, install and route. Map 1's landmarks and materials stay unchanged.
Work files: `output/hesper_hive/VL2/`. Heavy jobs: `maps/vharakesh/landmarks/tools/vl_heavy.sh` (two at once).

Order by value: 1 ribs/arches/horns as round tapered bone, 2 gap crags, 6 Demon Gate, 3 Ruins, 5 Hellforge,
4 Archive spire chitin, 7 palace, 8 coplanar faces (gate, hive-ship), 9 Hornholt (only if cheap).

## State

2026-11-26 12:40: round d (final) baked and **installed into output/hesper_hive/root** (12:37, `VL2/install.sh`
from `VL2/proot_d`; route.yml regenerated, 438 steps). Sheets: `output/hesper_hive/review/calibration/vl2-sheet_d.jpg`
(painting | d | r10 per V-O2 camera, HUD off; also `VL2/sheet_d.jpg`), close-ups `review/calibration/vl2-close_d.jpg`
(`VL2/close_d/`, cameras `VL2/close_cams.json`). Route and windowed load on the shared root: see "Rounds" (d).
Tiling: every GLB's tile report 0 partial tiles / cut pictures; build d: no faces in one plane, none back to back.
Not synced: the minimap image (tools/minimap.py wrote art/ui/install/icons_x2/hh_vharakesh.png; build.py carries it
into the root on V-O's next world sync; left to avoid a full build.py run beside other lanes).

2026-11-26 (start): read the plans, V-L.md, V-O.md (V-O2), sheet_r10. Baseline captures r10:
`output/hesper_hive/V-O2/views_r10/`.

## Tools (V-L2)

- `maps/vharakesh/landmarks/vlm.py`: `bone()` (round tapered curved bone: Catmull-Rom spine resampled by bend and
  ring width, 6-12 sided rings, keel ridge, a flared dark glass collar with a lip at the root and at an arch's far
  foot, ivory body wrapping a whole number of times), `bezier()`, `tusk_b()`; `rib_t`/`tusk_t` now call `bone` (every
  generator's ribs and horns are round); `bone_plates()` (chitin plates on a bone's keel); `crag()` (jagged eroded
  glass crag: jittered stepped rings, a ledge, a crown of points, lava-lit foot band and cracks); `face_ok()` /
  `safe_face()` (the importer's limits per exported triangle after whole-unit rounding: area 48, 2.5 degrees, 4 units
  across); `fill_over_arch()` (wall over an arch clipped at the wall top: no folded faces); `split_parts()` (meshes cut
  at 950 triangles, as the importer keeps non-affine quads split); `BONE_DETAIL` (Hornholt's kit at 0.6).
- `landmarks/tools/preview.py`: Blender Workbench preview of GLBs with the root's face textures (shape checks in
  seconds, before a map build).
- `output/hesper_hive/VL2/cycle.sh <tag> [bake]` (gen with the snapshot refreshed, two oymap builds, install into the
  private root `VL2/proot`, terrain materials, optional bake; V-L's lane gate), `cap.sh <root> <dir> <views|all>`
  (V-O2's quick tour on the lane gate), `lane.sh` (lane locks only, for bake.py which takes its own slot),
  `sheet.py` (painting | new | older per view).
- Found: a stale `.lighting` blocks the map's load ("cooked for different geometry"): rebake or drop it in a private
  root. gen.py's snapshot skips GLBs younger than 30 s (cycle.sh now waits).

## Rounds

- **a** (11:00, unbaked, private root): pipeline proven (importer accepts round bones after the per-triangle checks
  and 950-triangle splits); quick captures `VL2/q_a/`: causeway, gate, ruins read close to their paintings.
- **b** (11:05-11:50): unbaked captures `VL2/views_b/`, sheet built with `VL2/sheet.py`. Reads: l07, l10, l03, l06
  close to their paintings; l05 towers now obelisks with flesh cords; l11 blocked by the Descent's new horn plates (the
  camera stands at the north horn's foot: plates start a third up now). Bake failed first (the private root needs the
  `assets_source` sibling symlink, as V-O's stage). Route on the private root: stuck at step 113 beside Ruins tower 1
  (the new chitin blades leaned 1,100 out; now inside the old footprint, tower 1 side 640). The private root also
  lacked `hh_vharakesh.cinematics.yml` (oymap install does not carry it; cycle2.sh copies it from the root).
  Triangles placed: 78k after b (V-L 19k): rim horns at detail 0.6, causeway ribs 10 sides, forge dome ribs 6 sides.
- **b baked** (11:44): bake 31 min, `.lighting` 115 MB (r10: 63 MB, 7 building pages; b 16): the triangle count
  (78k placed) fills more lightmap pages. Captures `VL2/views_b2/`: brightness at the paintings' (means 38-67);
  bones read flat cream in the low storm light.
- **c** (11:45): face trims (bone rings every L/10, bend 18 degrees, Hornholt detail 0.45, two tendrils per face): 62k
  placed triangles. Baked in `VL2/proot`; route there after the bake (a stale bake makes the map refuse to load, so
  the first try failed at step 8 on the map move). `shell_joins.py` on c: V-O's 26 gap_return FAILs and the rough
  partials as r10 (V-O's shells; unchanged).
- **c baked** (12:08, `.lighting` 103 MB): captures `VL2/views_c/`; **route 438/438 passed** on `VL2/proot`
  (`VL2/runs/route.log`). Build warnings: only the hive-ship's 2 pairs left (the bow tear's peak reached the shell's
  crown at 1,400, so the cap outline crossed itself: the tear now stays 160 under the shell).
- **d** (12:3x, into `VL2/proot_d`): bones' concave side in ringed horn (`BONE_UNDER = 'hh_horn'`): shading and
  ridges like the paintings' horns (the pale keel side stays ivory).
- **d** result: `.lighting` 103 MB (r10 63 MB), bake about 25 min, ODM 27 MB, scene 9 MB (every BModel face listed);
  62k placed landmark triangles (V-L's 19k). Means against the paintings (r10 in brackets): l01 39/41 (43), l03 47/51
  (42), l05 56/57 (55), l06 50/57 (57), l07 54/61 (63), l10 38/39 (37), l11 40/43 (36), l12 47/44 (50).
- **d on the shared root** (12:40-13:0x, binary 12:37): **route 438/438 passed** (`VL2/runs/route.log`); windowed
  minimized load (`--isolated`, 40 s): 0 "load failed", 0 "failed", cinematics loaded.
- b details: bones everywhere, crags (l01), round Demon Gate (l10), Ruins towers and tendrils (l05), Hellforge
  at scale (l03), Archive talons (l06), palace (l11), Descent plates (l12), coplanar fixes (hive-ship bow cap
  tessellated, storm spire apron vs causeway deck, gatehouse/forge/palace/hall arch fills clipped, barracks 3 nudged).

## Open questions (option taken, cheapest to undo)

V-L's generators and GLBs before V-L2 are kept in `output/hesper_hive/VL2/orig_models/` and `orig_out/` (restore by
copying back and re-exporting).

1. **The Demon Gate follows l10, not D11's plan text** (plan: a curtain wall 3,072 wide with a horn-toothed jaw arch
   in its middle, the portal crown behind it). Taken: the painting's composition (round ring on a stair dais, flanking
   walls off its sides, bowls at the stair's foot); no jaw door. D11's door is now three faces in the ring's throat:
   the ring's back plate (mesh `door` of thing:lm_demon_gate, event 164, the route's), the vortex and the dead face
   (each row now carries `into: hh_d11.blv`, so whichever shows takes the click). Undo: the old demon_gate.py and
   rows_crown.py rows.
2. **Hellforge scale.** The hall 8 x 4 cells (was 6 x 2) under a banded dome, chitin crown, mouth 2,048 x 1,920, three
   chimneys 3,584-4,096 behind the dome; V-O's chimney fires moved with them in gen.py (`flames`). Same door, cell,
   terrace front and click meshes (`door`, `gate`).
3. **Ruins towers:** clean alloy panels (hh_alloywl at 2x) with geometric flesh tendrils instead of the veined tile
   (hh_alovgwl, which repeats as a pink diagonal wallpaper at any scale); the veined tile kept at 2x on the towers'
   feet; the wall in hh_alloywl at 1x (its holes and steps are on the 256 grid). A Codex/V-T "large veined alloy"
   texture would be the alternative.
4. **Bone roots** are flared collars of hh_glascl (dark glassy chitin) instead of a darker bone picture (hh_horn's
   ringed root read as basketwork); a V-T "bone root" tile (ivory fading to brown) would allow a true gradient.
5. **The Demon Gate's bowls** carry fire01 flames (gen.py `flames`, as the causeway's bowls).
6. **Barracks 3** (V-O's slot in rows_hornholt.BARRACKS) moved 0.25 cell east: its west wall lay back to back on
   spire 1's lava face.
7. **Storm Spire rock** now 0..2,048 behind the hatch and the apron from -768 (it lay 97 units under the causeway's
   deck end); the tower stands on it as before.
8. **Hornholt (item 9) not thinned:** at l09 the crowding is V-P's lanterns and banners, the guards and the two horn
   towers framing the avenue, not the kit's shapes; thinning means moving H-80 buildings V-W's raze and heart Lua
   name (not cheap). Its bones are round at 0.6 detail.

9. **Bone undersides in ringed horn** (`vlm.BONE_UNDER = 'hh_horn'`): bones get shading and ridges, but l07's nearest
   ribs read darker than the painting (mean 54 against 61). `BONE_UNDER = None`, or a narrower band (the
   `cos < -0.3` test in `bone()`), undoes it; a V-T "ivory to horn" gradient tile would be the proper fix.
10. **Lightmap size**: 62k placed landmark triangles fill 16 bake pages (r10: 7): `.lighting` 103 MB, about 25 min to
    bake. Kept; `BONE_DETAIL` per generator and `max_seg` are the knobs if load time or memory matters.

## Requests (for other lanes)

- **V-T (optional):** an ivory-to-horn gradient bone tile (pale keel, darker ringed root and underside) and a large
  veined Ancient alloy tile without the 256 diagonal repeat (the Ruins towers).
- **V-Q / next outdoor sync:** carry the regenerated minimap (`art/ui/install/icons_x2/hh_vharakesh.png`) into the root
  with build.py.
- **D11 plan owner (V-D/VD3):** the outdoor gate no longer has the jaw arch in a curtain wall (painting l10 taken);
  D11's door is in the ring's throat (open question 1).
