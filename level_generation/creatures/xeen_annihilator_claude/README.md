# Xeen Annihilator (Robot B), 2026-12-01

N3 of [MODEL_REMAKE_PLAN.md](../../../devdocs/xeen/MODEL_REMAKE_PLAN.md) §2, built by the model-remake agent
`xn-annihilator` (brief: [REMAKE_BRIEF.md](../xeen_model_audit_20261130/REMAKE_BRIEF.md); identity
`xeen:annihilator`). Row: the `robots` family in `assets_dev/worlds/xeen/source/monsters.yml` (block 11610), tier B
Annihilator (11611, level 62, Energy missile), met about 56 times (D6, DD-17, DD-22, FD-01). Darkside image 2
(`sprites/dark/002.mon`, `002.att`): a red-armoured war robot with a pointed hood and purple fins, a magenta Y line and
orb on the chest, two huge curved pauldrons, a six-barrel gatling gun for each forearm, carried on thin spider legs
with curved blade feet. Before: MM6's floating sphere robot (`mm6_rob1`). Patrol (A) and Autobot (C) stay on it.

Built with the [quadruped playbook](../CLAUDE_QUADRUPED_PLAYBOOK.md) (own rig, procedural clips, floor rules; its
"Rigid hard-surface creatures" section), [HD masters](../CLAUDE_HD_MASTER_REFERENCES.md),
[creature textures](../CLAUDE_CREATURE_TEXTURES.md), the [texture quality pass](../claude_shared/TEXTURE_QUALITY_PASS.md)
and the [LOD playbook](../LOD_PLAYBOOK.md); scripts adapted from `xeen_scorpion_claude/` (clips, floor rules) and
`xeen_guardian_claude/` (hand-built parts, emission, far LODs).

**State: installed and bound** (narrow carriage and scale 125 since the second pass, see below) (`tools/install_model.py --world xeen`; `Xeen Robot B` in
`assets_dev/worlds/xeen/models/actors.yml`). Seen in game in XD-21. Not accepted by the user. **Meshy: 15 credits.**

## Deliverables

| File | What |
|---|---|
| `assets_source/worlds/xeen/models/xeen_annihilator.glb` | installed source = `export/xeen_annihilator.glb`; cooked runtime copy in `assets_dev/worlds/xeen/models/` |
| `integration/actors.yml` | the Robot B binding as merged (scale 125, skin `annihilator_a`, sockets, events) |
| `work/anim_v1.blend` | keyed master (rig `Annihilator_Rig`, mesh `Annihilator`); `work/anim_base.blend` the locked UV layout; `work/clean_v2.blend`, `reduced_v1.blend`, `rig_v1.blend` before |
| `references_hd/` | five Codex masters (1536x1024), `CODEX_BRIEF.md`, `generation_runs*.json`, `codex_run*.log`, `selected_views_review.png` (with the native sheet) |
| `native/` | original frames `mon_0000..0007`, `att_0000..0003` with frame JSON; `sheet_codex.png` (Codex input) |
| `textures/` | `annihilator_basecolor_graded.png` (2K), `_normal_1k`, `_mr_1k` (R AO, G roughness), `_region_mask.png`, `_emission_rgb.png`, `_ramps.json`, `_material_classes.png`, `_ao_2k.png` |
| `review/` | `textured_sheet.png` (EEVEE at party eye height), `clips_quarter.png`, `frames_key.png`, `frames_death.png`, `red_sheet.png` (clay), `v2_sheet.png` (parts), `rig_sheet.png`, `pieces_sheet.png`, `raw_sheet.png`, `pelvisnow_sheet.png`, `region_classes.png`, `clip_gates.txt`, `floor_audit.json`, `texture_quality*.json`, `lod_scores_r40_25.tsv`, `ingame/`, `bestiary/` |

## Narrow carriage (2026-12-01, second pass)

The map check found the arms in walls where it stands in FD-01 (the blue force-field wall) and DD-22/FD-01 corridors:
the row's collision radius is 63 and the body reached 129 units (blade tips) and 118 (pauldrons) at scale 140. Fixed
in the pose and the scale, with no map rebuild and no new radius:
- `scripts/add_pauldrons.py` gave the two pauldrons (Meshy pieces 5, 6) their own bones `Pauldron_L/R` (children of
  Torso, pivot at their inner end; vertex groups only, the UVs and paint untouched).
- `anim.py` `CARRIAGE`: in every clip but AttackRanged the guns are pulled 10 cm in and 10 cm back and turned 5 degrees
  inward, the pauldrons fold 35 degrees up and 56 degrees back (raised, swept-back fins), the legs stand 22 cm tucked
  with the blades pitched 10 degrees in. AttackRanged swings the guns out to D2's wide pose while it fires (`open` 1)
  and opens the pauldrons only a tenth (`popen` 0.1). Hit and Fidget turn the torso less (3 and 8-9 degrees).
- Scale 140 -> **125** (D2's height measure gives 133): 169 units tall.

Widest point from the actor's axis (model metres, from `work/anim_info.json`; units at scale 125):

| | sideways (|x|) | any direction |
|---|---|---|
| Standing at rest | 0.632 m = **79** (pauldrons; guns 0.571 = 71, blades 0.562 = 70) | 0.85 m = 106 (gun muzzles ahead) |
| Walking / Running, worst frame | 0.659 / 0.674 = 82 / 84 | 0.915 / 0.929 = 114 / 116 |
| AttackRanged, worst frame | 0.672 = 84 (the open guns) | 1.018 = 127 (muzzles ahead) |
| Hit / Fidget, worst frame | 0.717 / 0.689 = 90 / 86 | 0.921 / 0.866 = 115 / 108 |
| Before (scale 140, D2 pose) | 0.84 = 118 (pauldrons), blades 129 radial | |

The guns still reach about 106 units straight ahead (they point forward); a wall in front of its face can still meet
the muzzles. The silhouette now differs from D2's standing frame: the pauldrons stand up and back like folded fins
instead of spreading sideways (they spread a little while it fires). The FD-01 check (`review/ingame/fd01/`, the map
checker's own camera spots) shows the corridor one clear of its wall; the force-field one stands beside the field with
its gun muzzle at the field's edge while it shoots.

The muzzle glow in the checker's frozen shot is the engine's charge glow of a ranged attack (the actors were shooting
at the party): Standing has no glow at the muzzles (only the lime bores' own emission), as `review/ingame/four_crop.png`
and the walking frames of `review/ingame/live_sheet.jpg` show; the glow appears in the attack frames only.

## Mesh (`scripts/prep.py`, `clean.py`, `drop_stubs.py`, `reduce.py`)

Meshy Smart Topology v1 (meshy-t2, 15k, from `00_three_quarter.png`): 13,646 triangles in 149 pieces, scaled to 2.00 m
wide, forward -Y. Meshy got the upper body right (hood, chest, pauldrons, gun housings) but laid the legs out left,
right, front and back with ball joints and a floating rear blade, and made the barrels soft tubes with slivers.
`clean.py` keeps the torso, hood, pauldrons, shoulders, gun housings with their collars and the pelvis core (rules by
piece position) and **builds the hard surfaces by hand**, crisp, with hard edges where they meet flat caps:
- **Gatlings** (per side, on `Barrel_s`): six barrels (10 sides) on a ring round a hub rod, from inside the housing
  collar to the muzzle; a clamp ring, the red band near the muzzle, a muzzle plate, and a recessed **bore** at each
  barrel's end (its floor lit lime green). The barrels spin about the gun axis.
- **Four legs** at the corners (L1 front left, R1 front right, L2 back left, R2 back right; L = +X), each in its
  vertical plane as in D2 and the masters: a red hip cap on the pelvis, a femur down and out to a low knee, a tibia up
  to a raised ankle knuckle, a long curved **blade foot** (quadratic Bezier, diamond section, sharp edges) arcing out and
  down to its point, and a blue cable along femur and tibia.
- `drop_stubs.py` (after the paint) removed three leftover Meshy rods at the pelvis (pieces 61, 65, 67) without
  touching the UV layout.

`reduce.py` collapse-decimates only the Meshy parts (torso 0.50, pelvis 0.40, housings 0.45). **LOD0 8,727
triangles** (Meshy parts 4,484; hand-built 4,243). Rest: 1.35 m tall (hood spike), 1.66 m wide (pauldron tips),
blade tips 0.92 m from the centre, gun muzzles 0.84 m ahead.

## Rig (`scripts/rig.py`, rigid)

`Body` (root, pelvis) > `Torso` (chest, hood; `Pauldron_L/R` added by `add_pauldrons.py`) > `Gun_s` (housing and elbow block, pivot at the elbow) >
`Barrel_s` (the gatling, spins about its own Y = the gun axis); `Body` > `Femur_k` > `Tibia_k` > `Blade_k`. Every
vertex weighted 1.0 to the bone of its faces (face attribute `bone`); 0 unweighted, 0 mixed. Socket bones
(non-deform, exported as nodes): `Socket_Muzzle_L/R` 3 cm in front of each muzzle (on `Gun_s`, so they do not spin),
`Socket_Core` in front of the chest orb.

## Clips (`scripts/anim.py`, 30 fps, procedural)

Legs: the blade tip is the foothold; the blade keeps its rest orientation turned with the leg's heading plus a pitch
(> 0 swings the tip out and up); the ankle target is the tip minus that blade, and Femur + Tibia reach it by two-bone
IK with the knee pole below. Floor rules every frame: the core is lifted when it sinks (applied inside the body pose so
the legs follow), a leg dipping under the floor gets its tip target raised.

| Clip | Length | What | Event |
|---|---|---|---|
| Standing | 2.0 s loop | hydraulic bob, torso sway and scan, gun drift | |
| Walking | 0.8 s loop | diagonal pairs (L1 + R2, R1 + L2), duty 0.6, 0.70 m per cycle | |
| Running | 0.57 s loop | the same, lower, duty 0.45 (a short flight phase), 1.00 m per cycle | |
| AttackRanged | 1.0 s | braces, both guns aim and converge, the barrels spin up; fires with recoil and a torso jolt, two more kicks, spins down (exactly one turn, so it ends at rest) | **release 0.50 s** (frame 15: the first recoil) |
| Attack | 1.0 s | rears on the hind legs, the front blades rise, then stab forward and down | **impact 0.433 s** (frame 13: blades at their furthest reach) |
| Hit | 0.5 s | jolts back and twists, guns flinch up | |
| Death | 1.5 s | shudders, the legs splay out, the body drops onto its folded legs (knees and flattened blades on the floor), torso and guns slump forward | |
| Dead | 1.0 s | Death's last pose | |
| Fidget | 2.0 s | scans left then right with the guns, a test spin of the barrels (one turn), the front left leg taps | |

Native timing: the bound descriptor's `rob2ata` has its contact frame 4 of 6 (0.5 s); the engine fits the clip's
wind-up to it. The clip names match the old Robot B binding except `attack_ranged`, which now has its own clip.

### Gates

`scripts/clip_gates.py export/xeen_annihilator.glb 125` (largest per-frame vertex step, second difference, loop
seam, lowest point in world units):

| Clip | Step cm | Accel cm/f² | Seam cm | Lowest units |
|---|---|---|---|---|
| Standing | 0.57 | 0.06 | 0.00 | -0.00 |
| Walking | 7.98 | 9.36 | 0.00 | -0.00 |
| Running | 8.59 | 10.50 | 0.00 | -0.00 |
| AttackRanged | 12.40 | 17.08 | (one-shot) | -0.00 |
| Attack | 31.70 | 23.66 | | -0.51 |
| Hit | 16.52 | 12.42 | | -0.00 |
| Death | 14.92 | 8.55 | | -0.58 |
| Dead | 0.00 | 0.00 | 0.00 | -0.58 |
| Fidget | 8.11 | 7.13 | | -0.00 |

Attack's 32 cm is the front blade tips during the stab (0.07 s). A first Death
had a 55 cm one-frame jump where the knee pole crossed the leg line (knees buckling up); the collapse now keeps the
knees low and lets the body settle onto them.

Floor audit (`floor_audit.py --world xeen --match 'Xeen Robot*'`, `review/floor_audit.json`): **Xeen Robot B: ground,
standing -0.0..+0.0, walking -0.0..+0.0, living lowest -0.5, corpse -0.58 world units, ok** (tolerance 2.5).

## Textures

UVs (`scripts/uv.py`, `uv_atlas.unwrap` defaults, the Torso 1.25x denser): PartUV charts, seam pass, sparrow
packing, **no fallback**. Meshy `retexture_v1` (meshy-7, 4K, PBR, original UVs; views 01, 03, 02, 04) returned the same
layout. `texture_quality.py export/xeen_annihilator.glb` (LOD0): **atlas 72.9 %, density p10/p50/p90 869/972/1185
(spread 1.36, the torso 1.25x denser by design), 214 islands, fragments 0.4 %, stretch p90 1.28**.

`scripts/compose.py`: colour 4K -> 2K once (Lanczos). The Meshy parts keep the paint, except the two side chest lights,
which the paint made purple and D2 shows **teal** (recoloured from their own disc shading). The hand-built parts get
clean colours from their part labels: barrels dark gunmetal (the paint's own light pattern, desaturated), muzzle plate
near black, bores lime green (bright floor, dark walls), hip caps the armour red; leg tubes and joints the paint
brightened 1.4x to the masters' light silver; the band, clamp, cable and blades keep the paint. Flat normals on the
hand-built parts. Gentle grade (`--fine 1.0 --local 0.3 --ao-strength 0.5 --contrast 1.06 --saturation 1.15`), the
lights restored after it (`keep_procedural.py`), `gutter_fill.py` last on every map. Roughness: armour 0.32-0.5, metal
0.3-0.55, blades 0.25-0.4, lights 0.2; metallic 0, specular left on (hard surface).

**Region mask and skin.** R red armour, G metal (silver, steel, gunmetal), B accents (purple fins, magenta lines, blue
cables), A lights. Only Robot B uses this body (D2 has one palette), so one skin, `annihilator_a`, the graded paint
itself (`scripts/tier_ramps.py`, fit in `textures/annihilator_ramps.json`); the mask lets a later row recolour it by
numbers. **Emission** (`emission_rgb.py`, a colour texture, factor 0.9, pulse 0.15 over 2.0 s): the bores lime, the
chest orb magenta, the side lights teal, the gun housings' small lime lights, the magenta chest line dimmer. The far LODs
get their own emission maps from their transferred light masks (`far_emission.py`).

## LODs

**8,727 / 4,361 / 3,472 / 2,161** (LOD1 `tools/build_actor_lods.py` through `scripts/lods_wrap.py`; LOD2/3 the
`repair.py` ladder in the project copy `lodrepair/`, run `mech`): r25_12 to r35_20 failed the LOD3 outline gate on the
thin legs and blades, **r40_25 accepted** (LOD2 outline 4.8 %, colour 12.7; LOD3 9.8 % / 10.5;
`review/lod_scores_r40_25.tsv`); `verify_far_only` OK; shadow LODs tucked. `lodrepair/work/mech/xeen_annihilator/`
keeps `r40_25.built.glb` and `bake_r40_25/` for map-only reruns (other steps and audit renders deleted for disk space).

## Binding (merged; `integration/actors.yml`)

Scale **125** (140 in the first pass): D2's standing frame (207 x 134 px of body) at the Xeen bindings' 1.34
units/px is 277 x 180 units; against the model's 1.35 m height that gives 133. At 125: **169 units tall, at most 79
units to the side at rest** (narrow carriage above).
`yaw_offset -pi/2`, `death_effect: explosion` (the family's blast as dying starts; the corpse then lies collapsed),
`cast: Attack` (no spell), `run: Running`, `stride_length 0.7`, `run_stride_length 1.0`, `upper_body_root: Torso`
(firing while walking moves torso and guns over the gait), sockets `muzzle_left`, `muzzle_right`, `core`, events
`attack_melee {impact 0.433}`, `attack_ranged {impact 0.5, glow [muzzle_left, muzzle_right], release muzzle_right,
glow_scale 0.6}`: both muzzles charge, the bolt leaves the right gun's muzzle (the engine takes one release socket).
Clips: `attack_melee: Attack`, `attack_ranged: AttackRanged`, the rest as before. No `scale_reference` (it was
Robot A's sphere).

`monsters.yml`, tier B: **`fly: N`** (decision below), `model: worlds/xeen/models/xeen_annihilator.glb`,
`skin: annihilator_a` (records). `scripts/bind_robot_b.sh` did both edits under `output/xeen_locks/bindings.lock`,
then `build_world.py` (monster_data row 11611: Fly Y -> N, the only change) and the actor-model validation.

## Decisions (mine, per the brief)

- **Robot B walks (`fly: N`).** The row inherited Fly Y from the MM6 robot stand-in. A flier with a missile is MM's
  ranged flyer: outdoors it hovers its radius + 512 above the party; a spider-legged body would then walk in the air,
  and the floor audit judges fliers by hover rules. The source's Annihilator is a legged machine, so it walks; it keeps
  its Energy missile and shoots from the ground. Patrol and Autobot still fly. Cheap to undo (one key) if the user
  prefers the old behaviour, but then the body needs a hover pose.
- **Hand-built legs and barrels** instead of Meshy's (wrong layout, soft tubes, a floating blade); the brief allows
  hand work where Meshy smears hard surfaces.
- **Four legs**, as D2 shows (two front with knees, two blades behind) and the masters agree.
- **One skin**: no other row uses this body.
- **Release at the right muzzle**, glow at both (the engine has one release socket per event).
- **Melee clip kept**: the robots' Attack 1 is a missile, so the AI shoots at every range; `Attack` (a blade stab)
  exists for rules that force a blow (MAW or a script) and keeps the binding's `attack_melee` meaningful.
- The collision radius stays 63: a wider radius (about 80 for the carriage, 106 for the muzzles ahead) would need
  FD-01, DD-17 and DD-22 rebuilt; the narrow carriage and scale 125 keep it within about 16 units of the radius sideways.

## Checks

- Winding: 0 inverted closed parts. Installed with `tools/install_model.py --world xeen` (cooked runtime copy).
- `build-xeen/game/openyamm --world xeen --headless-validate-actor-models`: **342 descriptors on 90 models, 0 refused**.
- `tools/xeen/check_actor_heights.py`: exit 0; **11611 Annihilator: h 188, drawn top 168, launches from its socket
  (ok)** (the right muzzle, about 99 units up).
- `tools/xeen/build_world.py --check`: **0 differ, 0 stale**.
- Floor audit and clip gates: above.
- In game (`review/ingame/`, XD-21, `build-xeen/game/openyamm` of 2026-12-01 09:46): `tour.yml` static model spawns of
  the installed GLB at 125 (`four.png`: Standing, AttackRanged at the release, Attack at the stab, Dead; `lod2.png`,
  `lod3.png`), `tour_live.yml` the bound Robot B spawned hostile (`live_*.png`: walking up, both muzzles charging,
  the bolt; `dying_*.png`: the blast and the collapse; `corpse.png`: the loot satchel after the engine's corpse sink).
  Exit 0, no model load errors.
- Bestiary: `capture_monsters.py --ids 11611`; before/after sheet `review/bestiary/before_after_11611.png` (D2
  standing and firing, the old sphere robot capture of 2026-11-21, the new capture).
- Textured renders: `review/textured_sheet.png` (EEVEE, party eye height 1.26 model m = 176 units, 4 m away).
- No review viewer was built (not in the brief's checks).

## Meshy credits: 15

| Job | Kind | Credits | Task |
|---|---|---|---|
| `smart_topology_v1` | image-to-3d, meshy-t2 smart-topology 15k, no texture, from `references_hd/00_three_quarter.png` | 5 | `01a2322e-dfd5-7462-9ad4-0ac037347d85` |
| `retexture_v1` | retexture, meshy-7, 4K, PBR, original UVs (`texturing/annihilator_upload.glb`), views 01, 03, 02, 04 | 10 | `01a2323b-65b9-7341-b8ac-061c34f24ca0` |

## Rebuild

```sh
TOK=<lease>; cd level_generation/creatures/xeen_annihilator_claude
TOK=$TOK scripts/step.sh inspect_raw.py; TOK=$TOK scripts/step.sh prep.py && python3 scripts/label_pieces.py
TOK=$TOK scripts/step.sh clean.py; TOK=$TOK scripts/step.sh reduce.py; TOK=$TOK scripts/step.sh rig.py
# uv.py refuses to run once texturing/annihilator_upload.glb exists (the paint belongs to that layout)
TOK=$TOK scripts/step.sh anim.py                 # [clip ...] reruns only those clips on work/anim_v1.blend
TOK=$TOK scripts/step.sh drop_stubs.py           # only on a fresh anim_base/anim_v1 (the three pelvis rods)
TOK=$TOK scripts/step.sh add_pauldrons.py        # only on a fresh anim_base/anim_v1 (the pauldron bones), then anim.py again
TOK=$TOK scripts/step.sh dump_uv3d.py; TOK=$TOK scripts/step.sh bake_ao.py
TOK=$TOK scripts/build_runtime.sh [--install]    # compose, grade, lights, gutter fill, ramps, export, LODs, skin, emission, far LODs
python3 scripts/clip_gates.py export/xeen_annihilator.glb 125
flock output/xeen_locks/bindings.lock level_generation/creatures/xeen_annihilator_claude/scripts/bind_robot_b.sh   # from the repo root
TOK=$TOK scripts/step.sh render_textured.py
python3 scripts/compare_sheet.py                 # after tools/xeen_site/capture_monsters.py --ids 11611
```

`scripts/step.sh` runs each Blender step through `output/xeen_model_remake/heavyslot.sh 16` and the creature lease.
Views: `views.py <blend> <prefix> [parts]` + `sheet.py`, `clip_sheet.py <n> quarter|side|front` + `sheet_join.py`,
`frames.py <out.png> <clip:frame:view> ...` + `join_frames.py`, `probe_pose.py <clip> <frame>` (per-bone heights),
`paint_views.py <glb> <prefix>`.

## Known limits and open points

- The blades are thin diamonds; at LOD3 (2,161 triangles) they keep their outline only at the r40_25 step.
- The legs' paint is Meshy's projection on our tubes (silver with a blue cable); the cable is our own geometry.
- The back of the torso has three purple discs from the paint (kept: D2 never shows the back).
- Fly N changes Robot B's behaviour outdoors in D6 (it walks and shoots instead of hovering): the user's call if
  that is unwanted.
- Radius 63 against a body 79 units to the side at rest and up to 106 ahead (the gun muzzles): see the narrow carriage.
- Not accepted by the user.
