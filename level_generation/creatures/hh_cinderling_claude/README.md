# Hesper Cinderling (`hh_cinderling`) + boss variant Crucible Mother

Lane C1 of the Hesper hive slice 1 (`level_generation/projects/hesper_hive/`, decisions H-7, H-8). New design from
the concept (`source/concept_crop.png`), not an MM sprite. Lane C1 produced this family under its 750-credit project allocation.

## Production on 2026-11-24

The final rigged mesh and its fixed original-UV layout are in `work/body_uv.blend`. Its 9,500 triangles use
65.1% of a 2K body atlas. The ordinary charts spread 1.10× and the denser head charts spread 1.16×. Four
HD reference views drove the 4K original-UV paint, then `hesper_hive/tools/creature_paint.py` produced the
2K graded base, normal, ORM, region and emission maps. The crimson hide, bone teeth and horns, black-red wings,
hot chest fissures and eyes stay separate across the three tiers and Crucible Mother. Emission above one quarter
covers 2.18% of the UV islands.

`scripts/retarget.py` and `scripts/anim_layers.py` fit the local jump attack and prone death. The leap rises
0.39 m with a 0.53 m forward excursion. Both hands reach at frame 22 of 43 (0.733 s). The foot stays planted
through anticipation and recovery. `scripts/finish_wings.py` rebinds the wing joins from `scripts/build_rig.py`
to the locked UV mesh and authors the claws’ forward reach. Wings now follow the upper spine where they attach
and the wing chain everywhere else. Walk and run strides are 1.0714 m and 1.1979 m. The 30 fps floor/edge audit
is in `work/motion_metrics.json`, and the contact sheet spans Attack, Death, Dead, Walking and Running.

The Mother carries `export/hh_cinderling_crucible.glb` on `Socket_Back`. The painted iron, bone braces and molten
top share a 74.3% UV atlas and four 1,800/899/450/219-triangle meshes. The warm material’s emission covers 7.22%.
The three body bindings use scale 100 and the Mother 300. The separate Cinderling and crucible Smart Topology
returns and the two 4K paints cost 30 Meshy credits in total.

## Final production checks

The final keys ground the prone corpse at the end of the leap rig’s Death and throughout Dead. Every animation frame was measured on the final skinned mesh. Maximum hand-edge stretch is 1.80×, arm stretch at the 99th percentile is 1.55×, wrist swing is 59.0° and forearm twist is 88.7°. The 30 fps attachment audit found zero detached parts over 572 poses. The separate 48 fps joint-motion report is `output/hesper_hive/C1/cinderling_final_jerk.txt`.

The source for these measurements is `work/body_uv.blend`. The fitting steps and retained rig are in the [Hesper C1 build instructions](../../projects/hesper_hive/lanes/C1.md). All four installed actor bindings plant their idle, walk and corpse correctly in native units. The four body levels have 9,500, 4,750, 2,373, 1,186 triangles. The first shared far-LOD candidate passed all silhouette and colour comparisons with transferred emission and zero inverted closed parts. The installed source SHA-256 begins `6c584e613ac4`. Its desktop model begins `90480b187648`.

The local viewer exercised 8 clips across four skins, and `review/playback/` holds 16 recordings at 1× and 0.5×. See `review/shots/` for the face, attack, three regular tiers, boss equipment front and back and the corpse. The [native photographs](../../../output/hesper_hive/C1/native/) show the tiers on outdoor and indoor maps, the bosses in combat and their two Hesper encounter rooms. The mounted Hesper package validates 35 actor descriptors on 12 models.

## First production session, 2026-11-23

| Path | What | State |
|---|---|---|
| `references_hd/00..04_*.png` | five HD masters (Codex), 1536x1024, alpha | gated, sha256 in `creature_3d_progress.json` `references_hd` |
| `meshy/smart_topology_v1/model_urls_glb.glb` | Meshy Smart Topology 15k from `00` | downloaded: 15,596 tris, 30 loose pieces (body 6,784 verts, 10 wing membrane/strut panels, 20 teeth, the tail barb) |
| `references_prop/00_three_quarter.png`, `01_side.png`, `02_top.png` | Codex references of the crucible (cast iron/basalt bowl, chitin bands with bone hooks, molten top, spout), 1024² alpha | accepted (`selected_views_review.png`) |
| `meshy/crucible_geometry_v1/model_urls_glb.glb` | Meshy Smart Topology 4k of the crucible from `references_prop/00` | downloaded, **not inspected yet** |
| `work/step1.blend` | cleaned body `Body`: welded, triangulated, scaled to 1.15 m skull top (H-7), feet at z 0, facing -Y, barb moved onto the tail tip (was 15 cm off); point attributes `part`, `wing` | done |
| `work/joints.json` | joints (`joints`), wing roots/wrists/finger tips (`wings`), tail centreline (`tail`) | done; X-ray `review/prep/joints_sheet.png` |
| `work/rig_v1.blend` | `Rig` (56 bones) + weighted `Body` | done |
| `work/anim_v1.blend` | `rig_v1` + 7 retargeted Mixamo clips (no layers) | intermediate |
| `work/anim_v2.blend` | **current master**: clips with ease, wing fold/flap, tail sway, floor, attack hop, head level; + `Dead` | first pass, see "Known faults" |
| `review/clips_v2_tq.png`, `clips_v2_side.png`, `attack_v2_tq.png` | clay clip sheets of `anim_v2` | |

Scripts (`scripts/`, Blender: `/snap/bin/blender --background --factory-startup --python-exit-code 1 --python <s> -- ...`,
run from the project folder): `step1.py` (args `meshy/smart_topology_v1/model_urls_glb.glb`) → `joints.py` → `build_rig.py`
(config `rig_config.json`) → `retarget.py -- work/rig_v1.blend work/anim_v1.blend` (clips and per-bone blend in
`clips.json`) → `anim_layers.py -- work/anim_v1.blend work/anim_v2.blend` (`layers.json`) → gates `stretch_gate.py --
work/anim_v2.blend`, sheets `clip_sheet.py -- <blend> <png> <view> <N> [clips]`. Helpers: `clay.py`, `grid_views.py` +
`grid_overlay.py` (fixed-frame grid renders for reading joints), `parts_info.py`, `probe_fbx.py`, `fbx_bones.py`,
`diag_wing.py`, `state_set.py` (progress-json key writer, run under `creature_workspace.py run`). The whole chain replays
in about 6 minutes.

## Route and decisions (rig and motion)

- **Skeleton**: B_* body chain (Pelvis, Spine/1/2, Neck, Head, clavicles, arms, legs, Toe0) on joints read from fixed
  grid views and refined on the mesh (slab centres), the spine set by hand in `rig_config.json`; Tail01-08 on the
  measured tail centreline; per wing `Wing_s_Arm` (shoulder blade → thumb-hook wrist) and `Wing_s_F{i}a/b` (wrist →
  each strut tip, two segments; tips = radial maxima of the wing outline); `Socket_Mouth` (head), `Socket_Back` (on
  B_Spine2, for the crucible attachment). **No finger bones**: the claws keep their spread rest pose (the source fist
  curls do not suit claws; deviation from the playbook's finger route, cheaper G5).
- **Weights**: Blender heat weights for body + tail with wing bones non-deforming; wing mask grown by connectivity
  from the wing tips (`joints.py`, blocked at the torso, head and arms); wing vertices inverse-distance (power 4) to the
  wing segments, blended into B_Spine2 within 13 cm of the root; a ring band across the wing/body seam leans on
  B_Spine2; back skin within 10 cm of each wing root follows B_Spine2; teeth and barb rigid; max 4 influences.
- **Retarget** (`retarget.py`): Mixamo WORLD rotation-change copy, D(t)=A(t)A_rest⁻¹, blended per bone between
  ABSOLUTE (our bone takes the source direction: arms, hands) and RELATIVE (our rest + the change: legs, because they
  are digitigrade and human shin/foot directions flatten the hock; pelvis, clavicles, neck, head); spine 0.3 relative.
  Forearms keep their swing only. Pelvis travel × leg ratio 0.774.
- **Clips** (Mixamo, local library, no paid animation): Standing = Mutant Idle (5.3 s), Walking = Mutant Walking (1.43 s,
  in place), Running = Mutant Run (0.87 s), Attack = Mutant Swiping 0.45-2.30 s (1.85 s; + a 30 cm hop and a 28° torso
  lift during the lunge, wings open with big beats), Hit = Zombie Reaction Hit (1) 0-0.9 s, Death = Mutant Dying (4.6 s,
  travel halved), Fidget = Mutant Roaring (5.4 s), Dead = last Death frame. attack_ranged should reuse Attack.
- **Layers** (`anim_layers.py`, H-8): wings folded half-open on the ground (arm 28° back, 22° down, fan 35 % closed),
  flap 7°/10°/18° in idle/walk/run (whole beats per loop), three 34° beats in the attack, limp droop in the death; tail
  travelling wave; floor per frame (lowest foot vertex) for idle/walk/hit/fidget, one offset per clip for run and
  attack (keeps airborne phases), whole body without tail/wings for the death; tail bones pitched to stay 2-6 cm above
  the floor; head pitch eased 60 % back toward its rest pitch (not in the death).

## Measurements (anim_v2 / anim_v1 weights)

`stretch_gate.py` edge stretch (max of length ratio and its inverse, every 2nd frame; last run on the weights now in
`rig_v1`): body p99 1.53-2.49 (Walking 1.62, Running 1.89, Standing 1.87, Attack 2.49), wing p99 1.19-1.70, wing max
2.6-4.9. Body max values 6-16x are single short edges (knee/hip creases, shoulder seam); not yet looked at in close-ups.

## Known faults / not done (first-pass clay)

1. Attack: Mutant Swiping turns the body ~70° to its right and ends bent to the ground; reads as a spinning swipe, not a
   leap at the party. Consider authoring the leap (or a Mixamo jump attack scaled down, travel removed).
2. Death ends on the back with the legs raised (Mixamo "dead bug"); acceptable but could be better (Zombie Death).
3. Shoulder/wing-root seam: no close-up review yet; body max stretch 13-16x on a few edges at the shoulders and hips.
4. No G6 contact gate (hands/claws vs body, wings vs head), no `sole_probe`/`jerk_probe`, no strides measured yet.
5. Mesh not reduced (15.6k tris; a swarm monster should be ~9-10k: decimate after weighting, head and hands protected,
   BEFORE the UVs).
6. Nothing textured, exported, installed or bound; no Crucible Mother work beyond the prop references and geometry.

## Original production sequence

1. Claim the lease (token above or a new claim) and look at `review/clips_v2_*.png`; fix Known faults 1-4 as needed,
   re-run `retarget.py` → `anim_layers.py` → `stretch_gate.py`.
2. Reduce the rigged body to ~9-10k tris (head, hands, claws, wing struts protected), re-check stretch.
3. UVs: `claude_shared/uv_atlas.py` `unwrap()` defaults (template `../mm9_magreeb_claude/scripts/uv_atlas_v8.py`; head
   groups `B_Head`, factor ~1.8), gate atlas ≥ 65 %, spread ≤ 1.3, fragments ≤ 3 %, stretch p90 ≤ 1.5; lock the layout,
   export the neutral upload GLB.
4. Meshy retexture (`meshy-7`, `enable_original_uv: true`, `enable_pbr: true`, `texture_resolution: "4k"`,
   `multiview_image_urls` = 01_front, 03_left, 02_back, 04_right), 10 credits; log it in SPENDING.md.
5. Compose: 4K→2K once, gentle grade, region mask (flesh / chitin / bone horns-claws-teeth / membrane / ember cracks),
   ramps for tiers A/B/C (H-7: A orange ember, B yellow-hot on darker flesh, C white-gold on near-black ash flesh) and
   the Crucible Mother (darker chitin, molten-gold ember); emission mask from the painted cracks
   (`claude_shared/emission.py`, per-tier factor, `openyamm_pulse`); `gutter_fill.py` last.
6. Crucible: inspect `meshy/crucible_geometry_v1`, scale to sit between the wings at Crucible Mother size (model space
   ~0.30 m wide at scale 1), UVs + retexture 4K from `references_prop/` (10 credits), emissive molten surface; separate
   GLB `hh_cinderling_crucible.glb` on node `Socket_Back`.
7. Runtime: export → `tools/prepare_actor_glb.py` → `build_actor_lods.py` → shadow LOD fix → `region_variants.py` →
   emission → `split_attachment.py`; LOD2/3 via `lod_repair_claude/`; `check_winding.py` 0; install with
   `python3 tools/install_model.py export/hh_cinderling.glb --world hesper --root output/hesper_hive/root` (and the
   crucible); `binding.yml` here (descriptors `HH Cinderling A/B/C`, `HH Crucible Mother` scale x3, yaw_offset
   -1.570796327, look `[B_Neck, B_Head]`, strides, attack impact event, attack_ranged = Attack); floor_audit; viewer and
   game captures. Run speed: the engine plays `run` above 2.4 × scale units/s.

## Meshy receipts at the first pause

10 of 750 spent, both logged in `level_generation/projects/hesper_hive/SPENDING.md`: smart_topology_v1 5 (row logged by
the lead), crucible_geometry_v1 5 (row "hh_cinderling crucible_geometry_v1", running total 70). Jobs: `smart_topology_v1` task 01a20a0d-31b0-72e4-bb58-4c3d172265d9
(SUCCEEDED, downloaded), `crucible_geometry_v1` task 01a20a16-e7b7-7307-b6b1-1816204fbe75 (SUCCEEDED, downloaded).
No job is in flight.

## Tier colours since 2026-11-25 (lane KC, DECISIONS H-77)

The ramps and glow colours of the skins the Hesper game binds are set after export by
`level_generation/projects/hesper_hive/tools/kc_apply.py` (SKINS), which also renormalises the shared HSD body mask
and gives the Pit Lord armour its pl_a/pl_b/pl_c variants. After re-exporting a model listed there, run
`kc_apply.py build <model>` and `kc_apply.py install <model>` instead of installing the export directly, or the
installed tiers fall back to the old red ramps.

## Fly (DECISIONS H-107, lane CM, 2026-11-28)

The user: "imps should be flying creatures". `scripts/fly_clip.py -- work/body_uv.blend work/fly_v1.blend
work/fly_clip.glb` adds `Fly` (33 keys, 32 frames at 30 fps, a 1.067 s loop): the rest pose's upright body and straight
digitigrade legs with Standing frame 0's arms, pitched 12 degrees forward (gaze kept level), legs trailing 22 degrees
and swinging against the beat, two wingbeats on the rest spread (18 degrees up to 48 down, a 40 % downstroke, the outer
finger segments lagging), the pelvis rising on each downstroke, a tail wave; one floor offset puts the lowest foot
2-8 cm above z 0 across the loop. Sheets: `review/fly/fly_v1_{left,front,three_quarter}.png`.

`scripts/graft_clip.py export/hh_cinderling.glb work/fly_clip.glb Fly <out> --check Standing` copies that one clip
into the accepted export by node name (Standing's keys matched exactly first; the meshes, skins, materials and the
other eight clips stay byte for byte). The pre-Fly export is `work/hh_cinderling_pre_fly.glb`. Installed with
`kc_apply.py build/install hh_cinderling.glb` and cooked for both profiles on 2026-11-28 08:42. The three Cinderling
bindings play Fly standing, walking, running and as the fidget (gait rate 0.8-1.5, stride 3.7 as the MM7 bat);
Attack, Hit and Death are the ground clips. The Crucible Mother keeps the ground clips and does not fly.
