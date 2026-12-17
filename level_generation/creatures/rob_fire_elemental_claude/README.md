# rob_fire_elemental: Rise of Baa Smoldering, Flame and Energy Elemental (N, lane L5 since 2026-12-11)

## N route (lane L5, 2026-12-11; coordinator: humanoid body inside MM6's flame shells, no Meshy for the flames)

Lease `engine:rob_fire_elemental`, owner rob_L5 (`work/lease.txt`). Masters passed the reviewers 2026-12-11
(`references_hd/reviews/`). Coordinator, 2026-12-11: the lava-crust bodice and skirt stay; tiers B and C reuse the
woman's body (one mesh); the base's cage bones and clips stay. Built 2026-12-11 (rev fe6: per-tier cage, clean LODs).

**Installed 2026-12-11** (user approved, all three tiers) with `tools/install_model.py <export> --engine`:
`assets_source/engine/models/rob_fire_elemental.glb` (sha 4debb7e2..., byte-identical to the export), cooked into
`assets_dev/engine/models/` (`review/gates/install_fe6.log`). Winding 0 on the source and the runtime copy;
`--headless-validate-actor-models --all-worlds`: 1378 descriptors on 416 models, 0 refused
(`review/gates/validate_actor_models_install.log`; nothing binds the file yet, the binding stays in the draft). The
review viewer is rebuilt from the installed source (`scripts/viewer_fe.sh install`, check_viewer clean); the composite
row is `work/row.json`, published with `rise_of_baa/scripts/publish_row.py fire_elemental` (check_composite exit 0,
27 families, `review/gates/check_composite_install.json`). Never re-export from the installed files.

### What was built (rev fe6)

Export `export/rob_fire_elemental.glb` (runtime normal convention via `tools/prepare_actor_glb.py`; the raw splice is
`export/rob_fire_elemental_spliced.glb` with `.splice.json`). Install target `engine/models/rob_fire_elemental.glb`
(draft binding: `rise_of_baa/bindings_draft.yml`, block "L5 fire elemental", monsters 808-810, skins rob_a/b/c).

1. Uploads (`scripts/prep_uploads.py`): alpha < 16 -> 0 and RGB zeroed under alpha 0 on every upload (st_00 16,112 px;
   tier C views 15-23k px each, the violet haze included).
2. Smart Topology of A's 00 (`requests/smart_topology_v1.json`, 5 credits) -> `scripts/clean_st.py` (interior head
   shell and a 13-face spike strand under the right arm removed) -> 12,948 triangles.
3. Rig (`scripts/rig_fit.py`, Meshy rig job for joint positions, 5 credits): decimated to 7,000 triangles with face and
   hands protected, fingers by connectivity, automatic weights with head/neck/leg rules; hair rigid on Head.
4. UVs (`scripts/uv_fe.py`, claude_shared/uv_atlas.py PartUV + sparrow): atlas 69.9 %, 43 charts.
5. Legs (`scripts/leg_split.py`): Smart Topology fused the lower legs at the knees, ankles and feet (as the
   reviewers predicted). Vertices below the crotch were labelled by the nearest leg polyline, weights cleaned to the
   own side (29 vertices), 15 bridge faces removed and both borders closed with fans (7 and 6 edges) -> 6,998
   triangles. Split everywhere, not hidden by the shells.
6. Retextures (meshy-7, original UVs, 4K PBR, multiview from `texturing/views_<t>`; 10 credits each) ->
   `scripts/textures_fe.sh`: prepare_maps (colour 2K, normal and metal/rough 1K), `scripts/maps_fe.py` (tier C
   de-specular: 5.06 % of texels pulled toward their surroundings, roughness raised to >= 190 there; emissive = hair
   mask x colour + crack top-hat: crack share A 1.3 %, B 5.6 %, C 1.8 %), gentle grade with the body AO, gutter fill
   last on all four maps.
7. LODs (`scripts/lod_loop.sh`: `lods_fe.py` with seam vertices held, then per level rounds that also hold the LOD0
   vertices around each escaping face, `lod_escape_points.py`): 6,998 / 3,200 / 2,800 body triangles, no face off
   its chart. The first LOD2 (1,867, ratio 0.005) collapsed the held seams too: 61 escaping faces, dark shards at the
   crotch and legs (`review/lod2_escapes/closeups.png`); LOD2 is now 40 % of LOD0 (the playbook ladder's 40 % step).
   lod_repair_claude's `repair.py` was not used: it re-collapses every primitive of the node, and the cage's far
   shells are mm6_fie1's hand-built ones (fewer segments, tiled scrolling UVs).
8. Splice (`scripts/splice_fe.py`): node rest = the mesh's A-pose, clip rotation keys kept and figure translation
   keys shifted, so joint world transforms equal mm6_fie1's in every clip; cage, fringe and fx re-expressed in the new
   bind. Three corrections, each measured:
   - hands drop their roll against the forearm (`TWIST_SHARE -1`): a 0.5 share doubled the wrist roll (Standing L
     72 deg vs the base's 34); now wrist and forearm roll equal the base's (`scripts/try_twist.sh`);
   - Attack: both upper arms turn out 13 deg under a raised-cosine window 0.34-0.76 s (after the 0.303 impact): the
     larger hands met at the gather (gap 1 mm vs the base's 58), now 51 mm (`scripts/hand_head_gap.py`,
     `scripts/try_spread.sh`);
   - flame-hair plume: above 0.2 m over the Head joint the Head weight hands over linearly to Cage5 (0.9 at the tip),
     so the plume rides the flame cage: in Hit it swung 480 mm out of the cage, now the worst body point outside the
     cage in Hit is the leg, as on the base (`scripts/cage_clear.py`, `scripts/try_hair.sh`).
9. Cage per tier (coordinator 2026-12-11; `scripts/cage_tiers.py`, `splice_fe.py cage=textures`): the cage, fringe and
   fx (attack flare, death bursts) of B and C get copies of their materials with the base textures re-ramped by heat,
   alpha, sampler, extras and uv scroll unchanged, as KHR_materials_variants under the same rob_b/rob_c variants: B a
   hotter yellow-white fire, C blue-violet with white cores (Maestro xm1042) and a blue to cyan-white fx ramp; A keeps
   MM6's. Ramps in `review/cage_tiers_preview.png`. `scripts/build_fe.sh` runs splice, prepare_actor_glb and winding.

### Checks (rev fe6; `scripts/run_checks_fe.sh fe6`, output `review/gates/checks_fe6.txt`)

- Winding 0 inverted parts. check_viewer clean (6 entries x 6 clips).
- texture_quality: atlas 69.7 %, density spread 1.15, stretch p90 1.19, fragments 0.5 %.
- reduction_uv_audit on the body: LOD0 0, LOD1 0, LOD2 0 (the cage Fringe lists the same counts as LOD0 and the
  installed base: its tiled UVs, not a reduction fault).
- Gates on the body alone (`strip_flames.py` copies; the cage strands are obstacles in the full run) against
  mm6_fie1's body: 4 new LOD0 rows: Attack upper_arm_roll R 60.1 (limit 60, base 54.7); foot_yaw R 40/36 and
  rest_sole_tilt R 43 (pointed feet: the heel/toe patches have no horizontal direction; the mesh joints are
  symmetric); walking_lift_min L 75 mm (the base floats 300 mm; this figure's pointed toes hang lower; it never
  touches the floor).
- Full-model gate run: head_penetration 200-245 mm in every clip (the cage strands pass through the plume, flame
  in flame) and arm_body_penetration up to 99 mm (forearms through the cage strands; the base has 27-88).
- Motion audit vs mm6_fie1 (bad %, base -> new): spine Attack 4.4 -> 5.0, Standing 2.6 -> 0.9, Hit 0.6 -> 1.0;
  legs 0 -> 2-3 (the split legs; the pointed feet are longer); head 0 -> 11-21 because the plume deliberately
  stretches between Head and Cage5 (shots `review/plume_fe4.png`: it reads as a flame trailing the head).
- Cage hull (`review/gates/cage_clear_fe6.json`): legs and toes trail out of the cage as on the base (worst 269 mm
  vs 196 mm), hands in Attack 214 mm (base 272).

### Review

Viewer `review/viewer/index.html` (tiers A, B, C and review-only copies without the flames). Sheets
`review/sheet_{a,b,c}_fe6.png` (per-tier cage) and `review/sheet_{a,b,c}_body_fe5.png`; cage ramps
`review/cage_tiers_preview.png`; LOD2 escapes before the fix `review/lod2_escapes/closeups.png`; close-ups `review/feet_arms_fe3.png`,
`review/attack_gather_fe2.png`, `review/hit_hair_fe3.png` (before the plume fix), `review/plume_fe4.png`.

Credits: 45 (Smart Topology 5, rig 5, retextures 3 x 10), primary account.

Open: the plume tip peeks a few cm out of the cage top in some frames;
hand palms keep the mesh's roll, about 65-70 deg off the base's.

### Plan as agreed before the build (kept for reference)

Base: the installed MM6 fire elemental, copied to `work/base/mm6_fie1.glb` (sha a6a78c5e..., never changed);
`scripts/base_inventory.py` -> `work/base/inventory.json`. It is an MPFB figure (Body_A/B/C materials, 2,998
triangles, 53 figure bones animated in every clip) inside the flame cage (Flame 2,128 and Fringe 912 triangles,
blended, unlit, `openyamm_uv_scroll` [0, 0.4]) with Fx quads, all skinned to 17 fx bones (Cage1-6, CageW1-6,
BurstL/R, FxStar/Sparks/Embers) that every clip animates (sway, breathing, attack flare, death swell). Clips:
Standing 3.58 s, Walking 3.58 s, Attack 1.42 s, Hit 0.96 s, Death 0.96 s, Dead 1.0 s. Rest bounds: figure x +-0.354,
y 0.36-2.02; cage radius 0.555, y 0.09-2.51; fringe 0.86; fx 1.25.

Plan (a V of mm6_fie1 with a new body; the cage, fringe, fx, fx bones and clip channels stay byte for byte):
1. Body: Meshy Smart Topology of tier A's master (the crust-covered woman with sculpted flame hair, A-pose,
   pointed toes; about 5 credits), cleaned, scaled to the base figure (head-to-toe as the MPFB figure, hair above it
   inside the cage top), triangle budget about 5-8k.
2. Rig: the base's figure skeleton. A temporary copy of it is posed to the Meshy body's A-pose, the body bound with
   automatic weights (fingers by connectivity), then that pose is undone so the rest equals the base's rest; the
   flame hair is weighted to Head (its own material, a slow upward uv scroll to be tried).
3. Splice into a copy of the base: Body_A/B/C primitives replaced, clips kept; arm/hand gate, cage clearance (hands
   and feet inside the cage in idle frames, as the base's known limit), floor.
4. Paint: tier A Meshy retexture from the masters (10 credits); tiers B (molten veins) and C (blue stone, lightning
   cracks) retextures from `tier_b`/`tier_c` on the same UVs (10 each), as KHR_materials_variants (rob_a/b/c),
   gentle grade and gutter fill; the cage stays MM6's in every tier (C: a blue-white cage tint is a later option).
5. LODs by the playbook ladder, viewer, gates, report before install.

## Earlier state (lane L8)

Orchestrator: [rise_of_baa/ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §5 (wave 2, T); lane brief
[rise_of_baa/lanes/L8.md](../rise_of_baa/lanes/L8.md). Status 2026-12-10: **not tiered**, waiting for the decision
"Smoldering, Flame and Energy Elemental (808-810): how should they be made?" (composite viewer `rise_of_baa/viewer/index.html#decisions`). The lease is released.

## Planned base

`worlds/mm6/models/mm6_fie1.glb (MM6 fire elemental)`; source a6a78c5e9ec0299546f1205b64967899a9ae3f069b2d907ce1a588b463269a21 assets_source/worlds/mm6/models/mm6_fie1.glb; cooked 630035abbe8e0b29c817fafa61d49ac26cf13fe81ae7dc33d95fd8983fc148a5 assets_dev/worlds/mm6/models/mm6_fie1.glb.

| Planned skin | Monster | Maestro |
|---|---|---|
| rob_fire_elemental_a | Smoldering Elemental (808) | `xm1040` |
| rob_fire_elemental_b | Flame Elemental (809) | `xm1041` |
| rob_fire_elemental_c | Energy Elemental (810) | `xm1042` |

## Why it stopped

Not tiered: Maestro's fire elementals are human figures (a dark-skinned woman wreathed in flames, a man inside a fire aura, a glossy blue man with white lightning seams), floating with one knee raised; MM6's fire elemental is a flame shell with no body inside.

Maestro shows human figures in fire (A, B) and a blue energy man (C); MM6's fire elemental is a body-less flame shell.

Options offered:

- N: a humanoid body (masters, Meshy, humanoid rig) with MM6's flame shells around it for A and B, emissive seams for C (recommended)
- T anyway on MM6's flame shell (colour only; blue for Energy)

## Pictures

- `review/silhouette_vs_maestro.png`: Maestro's three sets above MM6's fire elemental

The family's page in the composite viewer shows the planned base with its own skins (`review/viewer/`, built by
`rise_of_baa/scripts/rob_review_viewer.py fire_elemental` from the row's `viewer_source`).
