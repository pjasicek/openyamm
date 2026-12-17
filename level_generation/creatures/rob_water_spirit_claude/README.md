# Rise of Baa: Water spirit variants (rob_water_spirit_claude)

## F4 and F5 repair pass, v3

The original v2 files remain in `export/pre_f4/`. With the workspace lease active, run
`CREATURE_TOKEN=<token> bash scripts/build_f4.sh`. This starts from the three locked
`work/skinned_v1_<tier>.glb` files. No further Meshy jobs were needed.

- `ws_f4.py` removes the stray rods, snake heads and collar. It restores the underlying
  skin detail, seats both cuffs and fills 6.27 cm² of missing scalp. The old tail ring
  and cut end give way to a tapered 14-vertex rim with a closed tip. The new Sea Witch
  fluke has a fork 0.296 m deep before the final scale. Its side wall and both faces
  have matching texture. The ivory sash has painted folds and gold trim over 25,369 texels.
- `ws_clips.py` mirrors the open hand curl and turns the arms away from the torso. It
  interpolates the early Attack windup so the right elbow clears the crown and hood.
  The burst still leaves the hands at 1.0 s. In Death the right hand clears the belly
  and the left forearm clears the crown. Each of the 8 clips was sampled at 30 fps
  on both sides. The worst remaining hand contact was 0.4 mm, down from 16.3 mm.
- `fluke_scale.py` keeps the v2 fan dimensions and the splayed B hip fins. A and C
  use c25_12 in runs `rob_water_spirit_a_20261212_222453` and
  `rob_water_spirit_c_20261212_222720`. B uses c25_14 with topology preservation in
  `rob_water_spirit_b_20261212_223743`. At 12.49% the reduction dropped both hip fins,
  or split the negative-X plate in the shadow if topology preservation was enabled.
  At 14%, both fins survive in their own right in every colour and shadow mesh.
- `work/checks_f4_{a,b,c}.log` records motion, floor, winding, texture quality, UV,
  part and hand checks. There are no cuts through the fin plates or escaping UVs.
  A and C plates stay at least 2 mm above the floor. B’s lowest clearance is 8 mm
  in Death. The body still reaches 8 mm into the floor in Death and Dead. The large
  v2 flukes keep their lower texel density in exchange for the approved fan size.

| Tier | Triangles LOD0 / 1 / 2 / 3 | Coverage on 2K | Density p10 / p50 / p90 | Spread | Fragment area | Stretch p90 |
|---|---|---|---|---|---|---|
| A | 5,748 / 2,874 / 1,436 / 718 | 77.4% | 1126 / 1910 / 2092 | 1.86 | 0.3% | 1.51 |
| B | 6,352 / 3,175 / 1,587 / 888 | 78.6% | 1326 / 1739 / 2018 | 1.52 | 0.3% | 1.32 |
| C | 6,110 / 3,027 / 1,527 / 762 | 72.3% | 1207 / 1730 / 1962 | 1.63 | 1.9% | 1.28 |

`scripts/check_fluke_paint.py` renders both sides without lighting in
`review/fluke_albedo.png`. Both sides of A and C have zero white samples in the
unlit texture. In the viewer, highlights can still wash out the fin facing the light.
The thin crest edges, A’s free lower crest edge and fine painted face lines remain.
The before/after plates are in `../rise_of_baa/audit_20261212/water_spirit/fix_f4/`.
The new normal-map sidecars use the same desktop and Android settings as the other
Rise of Baa creatures.

### Installed 2026-12-12

`rise_of_baa/scripts/install_batch.sh` ran `tools/install_model.py --engine`, checked winding and source
identity, cooked Android and verified the desktop and Android cooks. Validation across all worlds
reported 1382 descriptors on 420 models, 0 refused. The viewer rebuilt from installed sources completed 24 clip
switches without a failure. The composite check passed. Receipts in `rob_eye_claude/work/install_batch.BxetDvGo/`.

| Model | Export and installed source SHA256 | Desktop SHA256 |
|---|---|---|
| `rob_water_spirit_a.glb` | `aeb0c1e20441d8843eaf64af1ad54d6a84dc2f711d6deab7f23c65e337245b74` | `1166faef1fc7ec1466462389573699214e9ecf0e901cdc8e48776d6611963fc3` |
| `rob_water_spirit_b.glb` | `a1f02ef0fe3766817adf2a77d132e63435c9da254d06336addd028cca0190aa5` | `7bb0b9373ecf049d2616a8e3e2c4b4ede645ebd0e068bd14c34cbe88f0906668` |
| `rob_water_spirit_c.glb` | `81193a53b0b0630ef115bca46525b408b67d4369d9cedef2e8ceefe3177dec05` | `e2daf4efce9670d32c28e4ac1922f14f3ec10973146d6fcac6be5a4633cc7eb1` |

The Rise of Baa bindings are still drafts. Earlier builds are recorded below.

## Earlier build history

V route (rise_of_baa/ORCHESTRATOR.md section 4.3). Lane L5 queues it after the Fallen Angel, Blooddrinker, Manticore
and Eye (coordinator, 2026-12-11).

Masters fixed and released by L1 (`rise_of_baa/work_l1/fix/before_after/water_spirit.png`): arms on the base, flukes
edge-on in B/C 02, B 01 hip fin and haze, C 02 tail back.

Leftovers to handle in the paint views:
- A 04: a faint ghost of the far hand by the hip (about x 1200, y 560 on the master): mask it out of the upload.
- B 01: a seam at y about 477: blend it.
- Every upload: clear alpha < 16 and zero RGB under it.

Base: `work/base/mm7_m282.glb`, MM7's Medusa (copied from the installed file, never changed). The project lease was
claimed as `engine:rob_water_spirit`; the base's own lease (`mm7:mm7_m282`) was not claimed, as it is only read.

## Tiers

| Tier | Monster | Maestro | Parts on the base body |
|---|---|---|---|
| A | Murky Elemental (811) | xm1046 | head crest (on Head), tail fluke (on Tail_27) |
| B | Abyssal Elemental (812) | xm1047 | spiky fin crown (on Head), hip fins (on Pelvis), tail fluke |
| C | Sea Witch (813) | xm1048 | frilled fin hood (on Head), tail fluke; the sash is paint only |

One file per tier (`export/rob_water_spirit_{a,b,c}.glb`), not one file with variants, because the tiers differ in
geometry. The base's snake hair, quiver, bow string and tail rattle are cut.

## Build (0 credits except the paints)

- Fits of each tier's masters to the base (`scripts/fit_views.py` side, `scripts/front_from_side.py` front: same scale
  and height, x from the torso band; `work/fit/`).
- Parts from the masters' outlines (`scripts/part_outlines.py`, `work/part_outlines.json`, `review/part_outlines.png`):
  crest, crown, hood and flukes are outline plates (solidify 8 mm) placed by `scripts/ws_parts.py`; the fluke lies
  along the tail tip's direction (the rest pose curls the tail left) on Tail_27. B's hip fins could not be separated
  from the silhouette and are procedural (a fan back and 30 degrees out from the hips, on Pelvis).
- UVs by `claude_shared/uv_atlas.py` (head x1.5): atlas A 79.2 %, B 80.2 %, C 75.4 %. Static upload
  `texturing/body_upload_v1_<t>.glb`, AO `textures/ao_v1_<t>.png`.
- Clips (`scripts/ws_clips.py`): the base's clips byte for byte, except Attack (a two-handed water burst instead of the
  bow shot) and the left hand's finger curl (relaxed from the bow grip).
- Runtime (`scripts/build_runtime_ws.sh v1 <t>`): splice -> prepare_actor_glb -> LOD1 seam loop -> shadow LODs ->
  ladder `c0.2499/0.1249` (c25_12 on all three) -> shadow feet -> winding.

## Meshy jobs

| Job | Input | Credits | Result |
|---|---|---|---|
| `body_a_v1`, `body_b_v1`, `body_c_v1` | meshy-7 4K retextures of `texturing/body_upload_v1_<t>.glb`, original UV, PBR, views 01 03 02 04 | 30 | SUCCEEDED (`review/meshy_v1_basecolors.png`) |

## Candidate v1 (2026-12-11, superseded by v2)

| Tier | LODs | Atlas | sha256 |
|---|---|---|---|
| A | 6371 / 3184 / 1592 / 794 | 79.2 % | d1b5b595fb53... |
| B | 6975 / 3487 / 1742 / 866 | 80.2 % | 88868cdea2a3... |
| C | 6603 / 3301 / 1649 / 823 | 75.4 % | c669fae6a64c... |

Checks (`scripts/run_checks_ws.sh v1 <t>`, `work/checks_v1_<t>.log`):
- Motion audit against mm7_m282: the worst region per clip is the same as the base's or lower (Running tail 10-11 %
  against 11.7 %, hands lower than the base's after the bow grip is gone).
- reduction_uv_audit: 0 escaping faces on every LOD of all three.
- Lowest posed point per clip equal to the base (Dead and Death -0.008 m, as the base).
- Winding: 0 inverted closed parts.
- Viewer `review/viewer/index.html` (three tiers): check_viewer 24 switches, 0 failed. Sheets
  `review/sheet_{a,b,c}_v1.png`.

Height: A's Standing top (the crest) is 1.844 model units, the base with its snake hair 1.799.

Draft binding: block "L5 water spirit" in `rise_of_baa/bindings_draft.yml` (monsters 811-813, scale 88.4 as the base
Medusa, height 160, radius 120, sounds 1250-1253; release from the right hand).

Open:
- C's sash is paint only (no cloth geometry).
- The A 04 ghost hand and the B 01 seam were masked and blended before upload (`scripts/prep_masters.py`); no trace shows in the sheets.

## Candidate v2 (2026-12-11, installed): coordinator review of v1

The coordinator compared v1 with Maestro's xm1046-1048 standing views: the tiers read right (A smooth pale cyan, B blue
with the spiky crest and hip fins, C electric blue with the fan crest and sash), but the tail fluke was far too small
(a small fin at the end of a snake tail; Maestro's is a huge fan), and B's hip fins maybe too. Fix made on the v1
exports, 0 credits, no rebuild (`scripts/build_v2.sh`; v1 kept as `export/rob_water_spirit_<t>_v1.glb` and
`_runtime_lod0_v1.glb`).

Maestro measured in his native frames (`scripts/maestro_rows.py`, `work/fluke/m46_v0_grid.png`, `m46_v2_grid.png`):
torso (navel to crown) 129 px; the fluke in the side view 2 is 128 px tall (1.0 torso) and 193 px across (1.5 torsos).
On the model the torso is 0.715 m (crown 1.745, navel at Spine1 1.03), so the target is a fluke about 0.72 m tall and
1.07 m long in the side view. v1's plates (`review/fluke_plates_v1.png`, 10 cm grid): A 0.28 x 0.66 m, B 0.58 x 0.81,
C 0.52 x 0.71.

`scripts/fluke_scale.py` moves only the plates (each a separate component on one joint in every LOD and shadow mesh;
`scripts/fluke_parts.py`) by one linear map in the plate's own plane, about a pivot under Tail_27 at the plate's lowest
point, so the lower edge keeps its height; UVs, weights and triangles stay, the 8 mm thickness too, the rig and clips
are unchanged. A taper (full map from 0.40 m from Tail_27, none inside 0.10 m) keeps the root the tail's size, so the
fan widens from the tail tip instead of a tall stalk. Parameters in `work/fluke/final/p_<t>.json`:

| Tier | Along the tail x up | Plate after (long x tall, m) | Torsos (Maestro 1.5 x 1.0) |
|---|---|---|---|
| A | 1.6 x 2.4 (the fork was slim) | 1.03 x 0.67 | 1.44 x 0.94 |
| B | 1.3 x 1.3 | 1.05 x 0.75 | 1.46 x 1.05 |
| C | 1.45 x 1.45 | 1.01 x 0.76 | 1.41 x 1.06 |

B's hip fins (Maestro xm1047 view 0: rays about 0.28 m out from the hips and 0.30 m tall; ours were 0.17 m long, 0.26
tall, 30 degrees out from straight back) are 1.8x longer and 1.2x taller, turned to 22 degrees out
(`work/fluke/fins/f10.json`). Further out they go into the floor where she lies on her side (Death -0.017 m at
30 degrees out, -0.157 m at 60 tipped 20 degrees down), so they stay closer to the body than Maestro's (`scripts/fin_variants.sh`,
`work/fluke/fins/run*.log`). The LOD3 reduction had dropped the left fin: it is restored on LOD3 and its shadow as a
mirror copy of the right one.

Checks (`work/checks_v2_<t>.log`):
- Part gate (`scripts/part_gate.py`, every clip at 30 fps): PASS on all three. The fluke's lowest point stays at +2 mm
  (B +29 mm) in every clip (the tail tip lies on the floor in all of them). No plate cuts the body, the tail coils or
  the arms, Fidget's coil and Death/Dead included; the plates' roots, set into the tail tip and the hips in the bind
  pose, are left out of the cut count.
- Lowest point per clip and the motion audit against mm7_m282: the same as v1.
- reduction_uv_audit against the grown runtime LOD0: 0 escaping faces on every LOD of all three.
- Winding 0 on all three.
- Texture: the paint is unchanged, so the fluke now has fewer texels per metre than the body (A 0.57, B 0.74, C 0.66 of
  the body's). The density spread rises from 1.16 / 1.27 / 1.20 to 1.72 / 1.49 / 1.61, over the 1.3 target, from
  the fluke alone; the body's density is unchanged. The fluke's UV islands are spread over the whole atlas
  (`scripts/fluke_uv_space.py`), so enlarging them means a new unwrap and either a rebake of the paint (0 credits, one
  more resample) or new Meshy paints (30 credits). **Accepted by the coordinator on 2026-12-11** as installed: the
  fluke close-ups in `sheet_a_v2.png` still read as crisp fin rays, and a rebake cannot add detail the paint does not
  have, so no rebake and no new paints.
- Viewer: check_viewer 24 switches, 0 failed. Sheets `review/sheet_{a,b,c}_v2.png` (last row: the fluke from the side,
  3/4 and rear, the hips from behind); plates `review/fluke_plates_v2.png`.

## Installed (2026-12-11)

Candidate v2 installed as `assets_source/engine/models/rob_water_spirit_a.glb` (sha256 9f62b3b957de...),
`rob_water_spirit_b.glb` (269bc16a2e49...) and `rob_water_spirit_c.glb` (24bab0235a6f...), each equal to its
`export/` file, with `tools/install_model.py --engine` (`scripts/install_ws.sh`, `work/install_ws.log`). All-worlds
actor-model validation through `rise_of_baa/scripts/validate_after_build.sh`: 1378 descriptors on 416 models,
0 refused. Composite row published (`work/row.json`, with its own `viewer_focuses`: the shared bounding-box guess
left the head focus empty on the curled tail; `scripts/republish_ws.sh`), review viewer rebuilt from the engine
copies (check_viewer 24 switches, 0 failed), check_composite clean (`review/gates/check_composite_install.json`).
Binding block "L5 water spirit" marked installed. Lease `engine:rob_water_spirit` released.
