# Rise of Baa: Manticore variants (rob_manticore_claude)

V route (rise_of_baa/ORCHESTRATOR.md section 4.3) on the installed MM7 Manticore `mm7_m278` (copy in
`work/base/mm7_m278.glb`, sha 8f238b9b...; the installed file is never changed). Tiers: A Venom (`references_hd/`),
B Corrupted (`tier_b/`), C Dread (`tier_c/`). The scorpion tail stays; one bat-wing pair (from tier A's prop) hangs on
Spine3; B and C differ by region mask and colour ramps.

Coordinator notes to act on: clear alpha < 16 and zero RGB under it before every upload; the wing bones are barely
darker than the membrane, so the wing region mask is built from geometry (raised finger bones), not colour; B's tail
segment count differs in 04 (paint from 00-03); C's ears are tall and pointed in 01/02 but small and round in
00/03/04, and the side views paint the ear tips as mane: mask the ears out of the front and back views.

## Meshy jobs

| Job | Input | Credits | Result |
|---|---|---|---|
| `wings_st_v1` | Smart Topology of `references_hd/prop_wings/00` (cleaned: `texturing/wings_st_00.png`) | 5 | SUCCEEDED: one symmetric bat-wing pair, raised finger bones over a thin membrane (`meshy/wings_st_v1/`) |
| `body_a_v1`, `body_b_v1`, `body_c_v1` | 4K retextures of `texturing/body_upload_v1.glb` with each tier's views | 30 | SUCCEEDED: `textures/rob_ma_body_<t>_*` |
| `wings_retexture_v1` | 4K retexture of the wings with tier A's prop views | 10 | SUCCEEDED: `textures/rob_ma_wings_*`; B and C by region mask and ramps |

Total 45 credits.

## Runtime candidate v4 (2026-12-11, superseded by v5)

Chain (`scripts/build_runtime_ma.sh v2`, log `work/runtime_v4.log`): `splice_ma.py` (base clips byte for byte, six
wing joints with keys per clip from `wing_motion.py`, body tiers as variants ma_a/b/c, wing tiers by mask and ramps)
-> prepare_actor_glb -> wing gate -> LOD1 seam loop -> shadow LODs -> ladder `c0.2499/0.1249` (run
`rob_manticore_20261211_161715`, c25_12) -> variant mappings on every LOD -> shadow feet -> winding.

Fixes in this candidate:
- Winding: four small closed pieces of the Meshy body were inside out (check_winding found 16 parts across the
  LODs; the base has none). `splice_ma.py` now flips closed parts with a negative volume and turns their normals out
  when they pointed in (4 parts, 131 vertices); winding 0 on every LOD.
- Wing blotches: Meshy painted dark blotches on the membrane that the masters do not have (`review/sheet_a_v3.png`).
  `scripts/wing_spots.py` replaces 77 compact dark components inside the wing charts (8 px from their edges) with the
  membrane's local colour and the texels' own fine detail; overlay `review/wing_spots_overlay.png`; the unfixed map is
  `work/rob_ma_wings_basecolor_before_spots.png`; gutter fill again after.
- Viewer framing: wider body focus for this 2.4 m creature.

Numbers: LOD 13,588 / 10,271 / 3,348 / 1,657 (wings 3,000 / 1,500 / 750 / 374); body atlas 66.0 % (1,586 islands, the
mane), wings 60.5 %. Checks (`scripts/run_checks_ma.sh v4`, `work/checks_v4.log`; the shared gates are for humanoids
and were not run): motion audit equal to the base per clip (worst region within 0.5 points); wing gate PASS on all
clips; joint lows as the base (Attack's front paw -1 cm as the base); reduction_uv_audit 0 escaping faces at LOD0,
LOD2 and LOD3, 32 at LOD1 (15 body, 17 wings, after five seam rounds); winding 0. Viewer `review/viewer/index.html`
(three tiers, variants resolved and ramps baked by `scripts/viewer_bake.py`; check_viewer 27 switches, 0 failed);
sheets `review/sheet_{a,b,c}_v4.png`.

Open:
- (Fixed in v5: it was a hole in the mesh.) One dark square stays on the left wing membrane, next to a finger bone (front and back faces, map boxes
  (1240-1380, 200-350) and (210-360, 1250-1390) of `textures/rob_ma_wings_basecolor.png`): it overlaps the bone, so
  a mask by roughness also wiped part of the bone (`scripts/wing_squares.py`, not applied). It needs a hand touch-up
  of the map.
- LOD1 keeps 0.76 of LOD0: the body atlas has 1,586 islands (the mane's strands) whose chart borders the seam-keeping
  collapse protects.
- The head close-up cell frames the wings from behind (sheet focus only).

Draft binding: block "L5 manticore" in `rise_of_baa/bindings_draft.yml` (monsters 802-804, scale 104.4 as the base;
86.5 would match MonList's 170 by the tail top).

## Candidate v5 (2026-12-11, installed): coordinator review of v4

The coordinator compared v4 with Maestro's xm1097-1099 standing views: the tier colours read right (A tan with a red
mane, B red with a dark mane and red wings, C spotted with white wings and red bones). Two fixes, 0 credits, made on
the v4 export without a rebuild (`scripts/build_v5.sh`; v4 kept as `export/rob_manticore_v4.glb`):

1. **Wing size.** Maestro's wings are about twice ours. Measured in Maestro's native frames (`work/maestro_v0_grid.png`,
   `work/maestro_v2_grid.png`): the tips stand 1.72 x the withers height above the back in view 2 and the span is
   2.52-2.6 x the withers height in view 0. `scripts/wing_size.py` measures the same on the model (the withers are the
   wing roots' height, 1.146 m):

   | | Tip above the back / withers | Span / withers |
   |---|---|---|
   | Maestro xm1097 | 1.72 | 2.52-2.6 |
   | v4 | 1.10 | 1.39 |
   | v5 | 1.77 (+3 %) | 2.55 (0 to -2 %) |

   `scripts/wing_scale.py` grows the wings 1.7x about each root joint in every mesh (LODs and shadows): the wing
   vertices move away from their root by their weight on that side's wing joints, the outer wing joints' rest
   translations and inverse binds move the same way, triangles, UVs and weights stay. The wing keys are made again by
   `wing_motion.py` with BASE_RAISE 20 (was 30: Maestro's V is wider) and new Dead and Death poses for the longer
   wings (`work/wscale/g4.json`: Dead L [65, -35, 45, 0], R [62, 35, 90, 0]; Death's middle keys raised so the falling
   wings stay above the floor). The Dead pose was chosen with `scripts/tune_wings.py`, `scripts/wscale_dead2.sh` and
   `scripts/side_colours.py` (`work/wscale/col_*.png`): with the wings this long, the poses that lay both wings on
   the floor crossed one wing through the other; in g4 one wing rests back over the tail and the other stands up
   from the body.
2. **The dark square was a hole.** The square that showed on the right wing in every tier's sheet was a missing
   quad in the Meshy membrane (the background showed through); the left wing had a smaller one by its root
   (`scripts/wing_holes.py`: two 4-vertex boundary loops on every LOD). `scripts/fill_holes.py` closes both on every
   mesh with two triangles each that reuse the loop's vertices (new vertices with one UV on LOD2 and LOD3, where the
   loop's instances sit on different charts). Meshy had also painted the hole's surroundings dark: two squares by
   the finger bone (front and back face) and a pale square, all painted out by hand
   (`scripts/wing_square_paint.py`: a polygon per patch from zoomed crops, cut at the bone's edge lines so the bone
   stays as painted, filled with membrane copied from further along the same bone and matched to the membrane round
   it; no roughness or colour selection; masks in `review/wing_squares_masks.png`), and the holes' UV quads and the
   dark rims round them painted with membrane (`scripts/hole_rims.py`). The paint runs on the maps embedded in the
   GLB (`scripts/swap_wing_maps.py`) and on `textures/` for the record; the unpainted maps are
   `work/rob_ma_wings_*_before_squares.png`.

Checks (`scripts/after_v5.sh`, `work/checks_v5.log`):
- Wing gate on every clip: PASS (no wing into the body, the tail or the floor; Dead lowest wing point +0.155 m,
  Death +0.002 m).
- Wing against wing (`scripts/wing_cross.py`): none in Dead; Death 2 frames as the wings settle (0.73-0.77 s);
  Running 4 of 19 frames where the tips touch above the back at the top of the stroke. v4's Dead pose crossed in every
  frame.
- Holes: 0 boundary edges on every wing LOD.
- Motion audit against mm7_m278 and the lows per clip: as v4 (body clips unchanged).
- reduction_uv_audit: 0 escaping faces at LOD0, LOD2 and LOD3; LOD1 15 body + 17 wing faces, as v4 (accepted).
- Winding 0. Texture: body atlas 66.0 %, wings 60.6 %.
- LOD 13,592 / 10,275 / 3,352 / 1,661 (wings 3,004 / 1,504 / 754 / 378).
- Height in Standing: 3.18 model units to the wing tips (332 game units at scale 104.4).
- Viewer: check_viewer 27 switches, 0 failed; sheets `review/sheet_{a,b,c}_v5.png` with close-ups of the right wing's
  membrane from the front and the rear in every tier (last row).

Scale 104.4, the installed MM7 Manticore's (coordinator): the body, its proportions and its clips are that
Manticore's, so these stand as big as it does; MonList's 170 matched by the tail top would need 86.5.

Accepted departures (coordinator 2026-12-11): the big mane; tier A keeps the segmented tail (Maestro's A has a smooth
tail with a bulb); LOD1 at 0.76 of LOD0.

## Installed (2026-12-11)

Candidate v5 installed as `assets_source/engine/models/rob_manticore.glb` (sha256 621cabbf25a9..., equal to
`export/rob_manticore.glb`) with `tools/install_model.py --engine` (`scripts/install_ma.sh`, `work/install_ma.log`):
actor-model validation 1378 descriptors on 416 models, 0 refused; composite row published (`work/row.json`), review
viewer rebuilt from the engine copy (check_viewer 27 switches, 0 failed), check_composite clean
(`review/gates/check_composite_install.json`). Binding block "L5 manticore" in `rise_of_baa/bindings_draft.yml` marked
installed with the scale reason. Lease `engine:rob_manticore` released.

## Audit fix F4 (2026-12-12) removed the whisker rods

The close-up audit (`../rise_of_baa/audit_20261212/manticore/REVIEW.md` row 1) found the base mm7_m278's two whisker
pieces as thick straight rods across the face (A black, B red, C tan; Maestro and the masters have none). They go on
every tier and LOD: `claude_shared/drop_parts.py` with `scripts/f4_parts.json` (two Head islands, 121 and 118
triangles at LOD0; 60 / 46 / 28 triangles at LOD1-3; the shadow meshes keep them, `--keep-shadows`, so their LOD
ratios stay). Meshy had painted a dark band on the face under the rods; drop_parts' new `repaint` /
`repaint_dark` / `repaint_skip` options clone-fill the texels within 5 cm of the rods that are darker than 0.55 of the
median there, on every tier's maps (C keeps its dark nose leather: on C the rods' middle under the nose is left out).
Run by `scripts/f4_whiskers.sh` (export and runtime LOD0 from `work/f4/*_before_f4.glb`, then
`run_checks_ma.sh f4`, log `work/checks_f4.log`).

Gates: winding 0; wing gate PASS; motion as v5 (differences in the second decimal from the removed vertices);
texture quality as v5 (body atlas 65.9 % against 66.0 %, stretch p90 1.04); reduction UV audit against the v5 source
painted as F4 (`work/f4/audit_src_v5_f4paint.glb`, json `review/gates/reduction_uv_audit_f4_src.json`): LOD1 15 body
and 17 wing faces, as v5. Proof: `../rise_of_baa/audit_20261212/manticore/fix_f4/ma_{a,b,c}_installed_{head,body}_before_after.jpg`.
Export sha256 089c42d9ceed7237... Install waits for the coordinator's word.

Stopped for the release (2026-12-12): the install word came, but the release stop arrived while `install_model.py`
was still queued for a heavy slot, so `scripts/install_f4.sh` was cancelled before it wrote anything. `assets_source`,
`assets_dev` and the cooked files are still the 2026-12-11 install. The candidate is unchanged (export sha256
089c42d9...); installing it later is `bash scripts/install_f4.sh` under a new lease.

## F4 and F5 installation on 2026-12-12

Installed ab7f6491 over 089c42d9. Removed the whisker rods and the second pair of eyes below the painted eyes.
Rebuild with scripts/f4_whiskers.sh from the pre-F4 originals. The extra eyes account for 60 faces on LOD0 and 51 on LOD1. The reviewed trial and final export have identical geometry, 41 images and 699 animation channels. Wing checks passed. The original painted source gives the same 15 body and 17 wing faces outside UV charts on LOD1 as before. Against the trimmed UV islands the audit counts 78 body faces. The other three levels are clean. The normal-map sidecar is now in use.
Winding clean on both copies. Desktop and Android textures checked. Actor validation refused no models.
The viewer switched 27 times with no failures. Composite viewer passed. Logs in
rob_manticore_claude/work/install_batch.5YLAcZGQ/.
