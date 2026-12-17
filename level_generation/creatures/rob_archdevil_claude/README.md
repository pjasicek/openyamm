# rob_archdevil (Rise of Baa: Archdevil 672, boss; Maestro xm1430)

## Audit F5: mane paint f5 (2026-12-12, audit lane F5, audit row 1; on f3b)

The lower mane was a flat black slab: the head set paints only the upper hair, and the mane pieces of the body set
were graded near-black with no strands. `scripts/mane_paint_ad.py` (run by `scripts/f3_rebuild_ad.sh` after
`ring_paint_ad.py`, before `fill_ad.sh`) rasterises bind positions per texel, takes the body-set part-1 texels behind
the neck (Y > 0.02, 0.40 < Z < 0.70, value < 0.16), keeps the UV pieces whose median height is above 0.50 (so the
collar's back stays), and gives them the head set's hair tone (Lab sampled 4-12 cm above the head hair's lowest point)
with vertical strand noise in cylindrical coordinates; feathered edge, chart borders re-filled from centre-covered
texels. 37887 texels. `scripts/f3_rebuild_ad.sh f5` rebuilt everything (far LODs r25_12 accepted). Gates as f3b: arm
gate equal (DodgeLeft R hand 1.3 cm as before), graft seam 2 bare edges per side (the accepted ring ends), winding 0,
bone stretching 0, reduction UV 0 escaping, texq atlas 72.6 % / 74.3 %, stretch p90 1.22. Export sha256 89a57c5f;
the pre-F5 export (ab25cab2) and base colour are in `work/before_f5/`. Proof
`rise_of_baa/audit_20261212/archdevil/fix_F5/ad_a_head.jpg`, `ad_a_motion_misc.jpg`. Left: a slight zig-zag of the
strand pattern on the mane's side faces, and the corpse (dropped for the release).

## Forearm and chain ring fix f3b (2026-12-12, F3 row 2, included in the F5 and F2 builds)

The forearm chain rings stood off the arm as open C-shapes because the forearm under them was broken. The Meshy
forearm skin was missing from t 0.43 to 0.62 (elbow 0, wrist 1), and the chain spiral stood in for it over a hole and a
6 -> 3 cm radius step to the devil's grafted hand piece. `scripts/f3_rebuild_ad.sh <rev>` does the following:
- `forearm_bridge_ad.py` (a copy of the devil's `wrist_bridge_dv.py`): the body is cut at t 0.38 and the hand piece at
  0.66. The hand piece's forearm is stretched up the axis, its radius tapered per angle to the body ring's, then joined
  by a zipper band, with one weight profile from t 0.28 to 0.92.
- `ring_fix_ad.py`: each ring is squared to the axis and its C is closed (gaps of 17-34 deg). Rings are shrink-wrapped
  6 mm off the skin, keeping their cross-section, and each ring gets one weight row (the mean skin row under it). The
  hand ring moves back from t 1.07 onto the wrist (t 0.955) as a double bracelet with the 0.885 ring.
- `ring_paint_ad.py`: ring texels of skin hue (43 %) are taken from the nearest clean chain texel. The a2c base colour
  is kept as `work/f3/ad_basecolor_a2c.png`.
- The build follows; `gates_py.sh` now ends with the graft seam gate.

`build_runtime_ad.sh` now runs `arm_clear_ad.py` twice. On the new forearm, the first pass estimated the left hand at
0.6 cm while its written keys left the hand 6 cm in the chest in Death. The second pass clears it: the arm gate reads
Death/Dead 0.0 on both sides.

Results:
- Graft seam: bare edges went from 55 to 2 per side; the 2 left are the closed ring ends. 2-3 skin vertices touch a
  ring in some frames (accepted by the orchestrator 2026-12-12; f3b goes to F2, then F5, one install at the end).
- Winding 0; bone stretching 0.
- Export sha256 ab25cab2; a2c export kept as `work/f3/rob_archdevil_a2c.glb`.

## Handoff 2026-12-11 (L2 stopped by the coordinator; the job moves to a new orchestrator)

**State: installed 2026-12-11, candidate a2c. Nothing is in progress.**
- The coordinator said a2c "read right against xm1430".
- Installed `assets_source/engine/models/rob_archdevil.glb`, sha256 `0f2756c4cd58c45fa431643aca62f6d9fbf56b52ee4d121c04a0d98f9e3befaf`. This is the same file as `export/rob_archdevil.glb` and `export/rob_archdevil_a2c.glb`.
- The cooked copy in `assets_dev` has sha256 `19517888ebf1623971cacbe911600a4902271b2dbe0de4c71e3365fad52989bd`.
- Winding: 0 on the export and on both installed files (`work/install.txt`, from `scripts/install_ad.sh`).
- Validation: the all-worlds actor-model validation (`rise_of_baa/scripts/validate_after_build.sh`) gives 1378 descriptors on 416 models, 0 refused (`work/validate.txt`, `work/validate_actor_models.log`).
- `check_composite.mjs`: exit 0, the archdevil row ready, no console errors (`work/composite_check.txt`).
- Binding: block `# >>> L2 archdevil` in `../rise_of_baa/bindings_draft.yml` (from `scripts/binding_ad.py`).
- Composite row: `archdevil`, updated by `scripts/row_ad.py`.
- Lease `engine_rob_archdevil` was released after the install (token `9992ef3a...`).

Next steps (not L2's):
1. H3 settles the binding height. It is 234 from the SFT; MonList row 671 says 136.
2. The integrator moves the draft binding into the engine bindings.

Decisions: the narrower tabard, its different sigil and the black mane are accepted (coordinator, a1). He keeps the devil's MM9 stand, not Maestro's crossed arms. He falls as the devil does, not burning to a skull.

Meshy: 25 credits, recorded in `creature_3d_progress.json`.

| Job | Task id | Credits |
|---|---|---|
| `archdevil_smart_v1` | `01a26403-6095-7500-bb4c-5a77a8ca2397` | 5 |
| `retexture_body_v1` | `01a26494-5df0-7639-a2e6-068dd8e6e8ec` | 10 |
| `retexture_head_v1` | `01a26494-7670-745c-9621-c6c3f2bcfe04` | 10 |


Lane L2 (`../rise_of_baa/lanes/L2.md`), a V of the Baa devil (`../rob_devil_claude/`, installed r6). **Installed
2026-12-11** (candidate a2c; coordinator: "read right against xm1430") with `tools/install_model.py --engine` as
`assets_source/engine/models/rob_archdevil.glb` (sha256 0f2756c4..., winding 0 before and after; `scripts/install_ad.sh`,
log `work/install.txt`); all-worlds validation 1378 descriptors on 416 models, 0 refused (`work/validate.txt`);
check_composite exit 0. Binding block `L2 archdevil` in `../rise_of_baa/bindings_draft.yml` (`scripts/binding_ad.py`;
height 234 from the SFT, MonList says 136: for H3). Output: `export/rob_archdevil.glb`. Review viewer: `review/viewer/`
(http://127.0.0.1:8912/level_generation/creatures/rob_archdevil_claude/review/viewer/). Composite row `archdevil` in
`../rise_of_baa/viewer/families.json`. Sheets beside Maestro: `review/maestro_{stand,head,clips}.png`
(`scripts/maestro_sheets.sh`).

## Route: the devil's rig, hands and clips on a new armoured body

1. Masters `references_hd/` 00-04 and the head turnaround `references_hd/head/` (L1, passed the three-reviewer
   gate). `scripts/prep_ad.py` -> `uploads/` (alpha cleanup as the devil's: >= 240 -> 255, < 8 -> 0, RGB zeroed under
   transparency).
2. Meshy Smart Topology `archdevil_smart_v1` (5 cr) -> `clean_ad.py`: registered onto the devil's clean body by a
   similarity ICP on the bare feet and hands, face attribute `part` by connected piece (body, horns, belt, pauldrons,
   forearm and calf chain rings, front and back tabard, small head pieces, greaves, tassets, pendants), head turned
   back to symmetry, right half mirrored.
3. `warp_ad.py` + `apply_warp.py`: the Meshy figure stands with its torso 8-12 cm behind its feet; a similarity ICP of
   the body onto the devil's skin, then three passes of a smooth displacement field (sigma 12, 8, 6 cm); the armour
   rides along.
4. `fit_ad.py` (the devil's fit config), `rig_ad.py`: the devil's MM9 STAGE1DEMON rig with its grafted MPFB
   five-finger hands; the Archdevil's own hands replaced by the devil's hand pieces; weights by closest point on the
   devil's skin, then per part (horns and head pieces rigid on Xhead, pauldrons one row per piece, belt and tassets
   with the thigh share moved to the pelvis, greaves on the calf); four tabard cloth bones `Tabard_F1-F2`,
   `Tabard_B1-B2`. `finish_dv.py` reduces by region.
5. `uv_ad.py`: `claude_shared/uv_atlas.py` body set (2K) and a separate head set (1K), uploads `uploads/meshy/`.
   Meshy retexture `retexture_body_v1` (10 cr, 01-04) and `retexture_head_v1` (10 cr, the head turnaround);
   `fill_ad.sh` (gutter fill), `compose_ad.py` (grade toward the masters, region mask, ramp `ad_a`),
   `compose_head_ad.py` (eyes and brow flames to emission), `bake_ao_dv.py`.
6. `build_runtime_ad.sh`: `export_ad.py` (also drops leftover Meshy claw fragments past the grafted hands:
   `HANDBITS`) -> the devil's MM9 clips and upright posture layer (`clips_mm9.py`, `posture_dv.py`, `half_keys.py`,
   floor fix) -> `tabard_keys.py` -> `head_bump.py` -> `arm_clear_ad.py` -> hand weights -> `build_actor_lods.py`
   -> `lod1_seamlock.py` -> shadow LODs, region variants, floor, winding fix, emission, checks, the LOD ladder.

## a2 (2026-12-11, the coordinator's three items on a1)

- **Tabard swing** (a1: 21 % bad cloth triangles in Walking against the 12 % region limit). `tabard_keys.py` now
  damps the spring (gravity 0.35, damping ratio 0.75), low-passes each link's angle track (5-tap binomial, looped
  clips wrap), raises the upper link when the lower one would bend more than 28 deg past it (up to four passes) and
  holds the lower link within 28 deg of the upper. The front panel keeps its sway (upper link up to 54 deg in
  dodges and walks).
- **Hands in Death and Dead** (a1: 3.6-5.6 cm into the body). `arm_clear_ad.py` treats Death and Dead as one fall
  (Dead holds Death's end pose): per arm, the frames where the hand is inside the body, a raised-cosine window over
  them, held through Dead when the contact lasts to Death's end; the upper arm turns about the direction (contact
  normal, lateral or pelvis forward, both signs) that clears the hand below 0.6 cm with the least angle. Left 11.7 ->
  0.5 cm (6 deg), right 6.0 -> 0.5 cm (12 deg). The old `arm_bump.py` (lateral only, a 9 deg pop into Dead) is gone.
- **LOD1 off-chart faces** (a1: 34, colour error up to 22.7). MeshLab's texture-aware quadric still let faces cross
  charts (25-29 escapes, `lod1_tex.py`, not used). `lod1_seamlock.py`: a half-edge collapse that locks every
  glTF-topology border vertex and refuses a collapse that breaks the link condition, turns a normal past 50 deg, flips
  a UV triangle or puts any of 28 barycentric samples off the face's own chart in the LOD0 chart raster; cost is the
  quadric error only (`SEAMLOCK_WK=0`: the skin term at 40 kept the weights but cost LOD1 3 % of outline, 2.4 ->
  5.4 % against LOD0 in `lod_outline.py`, and the far-LOD ladder, which scores LOD2 against LOD1, then refused every
  step). `reduction_uv_audit` on LOD1: 0 escapes.
- **a2c: arm clear again.** After a2's build the arm gate still read the left fingers 2.6 cm inside the right hand
  (the hands clasp in the fall) and one Dead frame of the right hand 4.4 cm under the tabard: `arm_clear_ad.py` had
  left the tabard and the other hand out of the body and sampled only Dead's first key. It now counts the tabard and
  the other hand as body and samples every Dead frame; rerun on a2's export (`scripts/a2c.sh`, kept in
  `build_runtime_ad.sh`): left 2.6 -> 0.3 cm (24 deg, pelvis-forward axis), right 10.0 -> 0.0 cm (21 deg).

### a2c results (`review/gates/summary.txt`)

| Check | a1 | a2c |
|---|---|---|
| Cloth region, worst clip (motion audit, bad triangles) | Walking 21 % | DodgeLeft 0.6 % (Walking 0.4 %) |
| Hands in body, Death / Dead (arm gate, cm) | L 3.6 / 5.6, R 4.0 / 5.3 | 0.0 / 0.0 both sides |
| Hands in body, other clips | - | DodgeLeft R 1.3 cm in 2 frames, the rest 0.0 |
| LOD1 faces off their charts (reduction_uv_audit) | 34 (colour error 22.7) | 0 (LOD2, LOD3 also 0) |
| LOD triangles (body + head) | 9,371 / 4,685 / 1,670 / 532 | 9,371 / 4,683 / 2,335 / 1,157 (ladder step r25_12) |
| Winding, bone stretching, floor | 0, 0, within 2 mm | 0, 0, within 2 mm |
| Worst region beyond Standing | Death head 8.8 % | Death head 8.8 % (MM9 clip, unchanged) |

Close-ups: `review/hands/a2c_death_sheet.png` (Death 1.75 s, 2.2 s and Dead, front / side / top). Sheets beside
Maestro xm1430: `review/maestro_stand.png`, `maestro_head.png`, `maestro_clips.png`.

## Known differences from Maestro (accepted)

- The tabard is narrower than Maestro's and its sigil differs (coordinator, a1 review).
- The paint gives him a black mane.
- Maestro stands with his arms crossed; the model keeps the devil's MM9 stand. Maestro's death burns him to a horned
  skull; the model falls as the devil does.

## Credits

25 in total: `archdevil_smart_v1` 5 (task `01a26403-6095-7500-bb4c-5a77a8ca2397`), `retexture_body_v1` 10
(`01a26494-5df0-7639-a2e6-068dd8e6e8ec`), `retexture_head_v1` 10 (`01a26494-7670-745c-9621-c6c3f2bcfe04`); all in
`creature_3d_progress.json`.

## F2 installation on 2026-12-12

Installed dbf6b04c over 89a57c5f. The chest now settles near the floor. The hands clear the torso and the tabard settles with the body.
Rebuild with scripts/corpse_fix.sh on work/ad_pre_corpse.glb. build_runtime_ad.sh also applies it. Only Death and Dead change. The cloth bones are simulated again with the body in its new pose. The torso rests 2.38 cm up, the pelvis 0.38 cm up. No transition jump or hand penetration. All 3,968 other animation channels, 8 meshes and 27 images match the previous export. The normal sidecar is included. Two exposed edge endpoints per side and contact with 2–3 skin vertices on the rings remain as in F3. Proof in audit_20261212/archdevil/fix_F2/.
Winding clean on both copies. Desktop and Android textures checked. Actor validation refused no models.
The viewer switched 18 times with no failures. Composite viewer passed. Logs in
rob_archdevil_claude/work/install_batch.Tzk4CyLc/.
