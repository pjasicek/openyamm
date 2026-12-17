# rob_magog: Magog King (Rise of Baa, lane L2), T of rob_devil

## Wrist graft fix f3b (2026-12-12, audit lane F3; INSTALLED 2026-12-12 by rise_of_baa/scripts/f3_install.sh, work/install/)

The devil's wrist fix carried over: `scripts/f3_rebuild_mg.sh <rev>` runs `wrist_bridge_dv.py` (a copy of the devil's)
on mg_v1 -> `work/mg_v2.blend`, `seam_tone.py` on the mg1 base colour (kept as `work/f3/dv_basecolor_mg1.png`), the
gutter fill on the devil's layout, `build_runtime_mg.sh`, viewer and `gates_py.sh` (now with the graft seam gate).
f3b widened the retone zone to t 0.55-1.04: the "diamond holes" on the supinated right forearm were dark paint at
t ~0.7. Graft seam gate PASS, 0 open edges in every clip; winding 0. Export sha256 0bc27953; mg1 export kept as
`work/f3/rob_magog_mg1.glb`.

Status: **installed 2026-12-11** (coordinator: mg1 accepted, T of the approved devil route): `tools/install_model.py --engine`
-> `assets_source/engine/models/rob_magog.glb` (sha256 1aca6981...; cooked copy 0d2a584e...), winding 0 on both,
actor-model validation 1,378 descriptors / 416 models, 0 refused (`work/install.txt`, `scripts/install_mg.sh`). Draft
binding appended to `rise_of_baa/bindings_draft.yml` (height 200, MonList's 48 noted for H3); composite viewer row
`magog` in `rise_of_baa/viewer/families.json`, family viewer rebuilt by `rob_review_viewer.py magog`, check_composite
exit 0. 0 Meshy credits.

- Rows: MonList 672-674 and 680 ("MKgog A/B/C"; ids 673, 674, 675, 681), Maestro set `xm1077` for all four, one
  palette, one tint.
- Base: `rob_devil` r5 (installed 2026-12-11), read from its project `rob_devil_claude/` (its `work/uv_v1.blend`, the
  final texture set, the donor GLB, `work/fist.json` for the palm frame). Nothing in the devil project or in
  `assets_dev` is changed.
- Output: `export/rob_magog.glb` (new file, ORCHESTRATOR §5: "4.5 plus a tail, fire socket").

## What differs from the devil

1. **No whip.** The whip's 1632 faces, its 24-bone chain and `Socket_WhipTip` are removed; the right hand is open
   (no fist keys).
2. **Tail** (`scripts/magog_mesh.py`): a tapered tube (10 sides, 42 rings, radius 5.2 to 1.5 cm, 1.33 m) through the
   MM9 STAGE1DEMON tail chain (`Xtailbase` .. `XtailE`, unweighted in the devil, animated by every MM9 clip), from
   3.5 cm inside the lower back (between the back loincloth flaps) to a barbed arrowhead on `XtailE`. Weights
   blend between neighbouring tail bones; the root ring is held by the pelvis over 10 cm. No Meshy part was needed.
   - UVs: the body atlas has only scattered gaps (80 % occupied after dilation), so the tail lives in the **1K head
     set** (head material, HeadUV; 41 % free): four tube strips and the arrowhead, 420 px/m.
   - Paint (`scripts/compose_mg.py`): the largest all-skin square of the body set (179 px), fine detail only (the
     muscle shading removed), mirror-tiled along and round the tube; normal flattened to half; region skin.
3. **Floor**: `scripts/tail_floor.py` bends the tail up on dense keys where it dipped (AttackRanged -16 cm, Hit
   -5 cm, Death -18 cm before; all at or above the margin after, max 16 deg), corrections spread in time. The floor
   pre-pass hides the tail (`prefloor.py ... Xtailbase`) so the corpse is grounded on the body.
4. **Fire hand** (`scripts/fire_hand.py`): Maestro holds the flame on his upturned right palm in every stand and walk
   frame. Standing (0.9), Fidget, Fidget2, Walking, Backpedal (0.85) blend the right arm toward a carry pose held
   relative to the clavicle (upper arm down and out, elbow ~100 deg, forearm forward and up, palm up; the 103 deg
   supination split 60 % forearm, 40 % hand) and open the four fingers (0.75 toward rest).
   `Socket_Palm_Right` (non-deforming bone on the right hand, 4.5 cm off the palm) carries the flame: a clip effect
   in the binding (`openyamm:fx/creature_fire_hand` on the idle and walk clips) and the ranged charge and release.
5. **Attacks**: attack_ranged = AttackMelee (the overhead right-arm swing read as the throw: palm fastest and
   forward at 0.30 s, release there, glow on the palm during the wind-up); attack_melee = AttackMelee2 (both hands
   forward, reach at 0.40 s).
6. **Tiers** (`textures/mg_ramps.json`): regions leather (loincloth), bone (horns and teeth, head set: faces grey
   in the body paint), skin. mg_a skin at Maestro's hue (xm1077 lit median 172,58,22, hue 14 + 6 deg) and value
   (three quarters of the way), ivory horns; mg_b burnt red-orange; mg_c amber gold (our choice: the rows share one
   art set). Eyes glow (head emission) yellow / orange / white-gold.

The devil's r5 posture (upright, 18 deg knee, 20 deg toe-in), head clearance in Death, Death arm bump and hand
weight clusters carry over unchanged (same scripts, copied).

## Build

`scripts/build_runtime_mg.sh` (env `SKIP_EXPORT=1` reuses the export, `LADDER_SKIP=1` skips the far LOD ladder):
`magog_mesh.py` (Blender, once: `work/uv_v1.blend` -> `work/mg_v1.blend`, `work/tail_uv.json`) and
`compose_mg.py` (textures) come first. `scripts/final_mg.sh`: viewer, shots, numeric gates, run_gates, check_viewer.

## Not in this model (Maestro has them)

The crown of small spikes on the skull, the spikes down the spine, on the shoulders and the hips, the metal cuffs on
wrists and ankles, and a body without the loincloth: all are new geometry (V work), not a T. The devil's loincloth
and necklace stay.

## Numbers (candidate mg1)

- Triangles: LOD0 9,083 (devil 9,887 with the whip), LOD1 4,540, LOD2/LOD3 by the ladder (r25_12, own unwrap).
- Atlas: body 70.1 % (stretch p90 1.21, spread 1.15); head set 64.4 % (stretch p90 1.34), density spread 3.7: the tail
  strips run at 420 px/m beside the face's ~1,000.
- Motion against MM9 STAGE1DEMON: Standing 0.66, Walking 0.82, AttackMelee (the throw) 0.56, AttackMelee2 (melee)
  0.64, Death 0.87; worst region beyond Standing head 8.3 % (Death), under 12 %.
- run_gates: 949 FAIL (devil r5 921, MM9 927, same config). Above the devil: arm-body penetration 25 vs 11 (Death and
  Dead, the open hands lying on the body), elbow flexion 112 vs 96 (the ~100 deg carry), rest sole tilt 6 vs 0
  (Standing/Fidget, 4.9 deg against 3).
- Tail floor: every clip at or above 1.5 cm (Death and Dead 0.6 cm, lying on the floor). Death -> Dead continuous.
- arm_hand: 0 frames over 1 cm in every living clip; Death/Dead hands 2.1-2.8 cm into the body (lying).
- Winding 0, bone stretching 0, LOD0-LOD3 UV audit 0 escaping except LOD1 body 11 (colour error 1.6).
- check_viewer exit 0 (54 switches, no console errors).
- Binding draft: `binding_draft_block.yml` (appended to rise_of_baa/bindings_draft.yml).

## F2 and F5 installation on 2026-12-12

Installed a391a7b6 over 0bc27953. The horn roots now meet the scalp cleanly and the torso comes to rest on the ground.
Apply scripts/corpse_fix.sh from work/mg_pre_corpse.glb to work/mg_grounded.glb, then run work/paint_audit.sh and work/paint_far.sh. Rebuilds apply the pose at the end of lods_ladder_mg.sh. All 3,872 other animation channels, 8 meshes, nodes and skins match. The arms clear the body in Dead. Both grafts pass all 18 clips. Left knee compression flags increase from 2 to 8 faces in Death as the leg straightens. No visible opening in the final pose. The inherited 11 LOD1 body UV warnings remain. The head has none.
Winding clean on both copies. Desktop and Android textures checked. Actor validation refused no models.
The viewer switched 54 times with no failures. Composite viewer passed. Logs in
rob_crusader_claude/work/install_batch.dQGIRUXX/.
