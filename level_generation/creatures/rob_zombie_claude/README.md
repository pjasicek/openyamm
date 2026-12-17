# rob_zombie: Rise of Baa Infected Dead and Putrid Walker (772-773), R route (lane B3)

Orchestrator: [rise_of_baa/ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §4.5, §4.7; lane brief
[rise_of_baa/lanes/L8.md](../rise_of_baa/lanes/L8.md).

**Installed 2026-12-13.** See the final section for the R repaint. The original L8 notes describe the earlier T model.

## Base

- `assets_source/worlds/mm7/models/mm7_m438.glb` (MM7 zombie, reduced), sha256
  `a375a76f91e2a22f73344f95cbece6a409b4179daa5d38be059f200279da6677`; cooked `assets_dev/...` sha256
  `fcc59977b354da40ff7d9b5e0d10cd666db4683ca00455b9aedac9ead9f70d0b` (differs by design). Read only.
- Base region 0 = trousers (and the headband in the head set); the skin is unmasked. The held forearm is a separate
  attachment (`mm7_m438_forearm.glb`) the binding may keep or drop.

## Silhouette check (`review/silhouette_vs_maestro.png`)

A (xm1229) and B (xm1230) are bare-chested in ragged trousers like MM7's zombie. **C (xm1231, Plague Zombie) is not
tiered**: shirt, helmet, one boot and a pickaxe need parts (decision `zombie_c` in the composite viewer).

## Colours (Maestro stand frame a, view 0, mean × 1.3; `rob_rat_claude/scripts/maestro_colours.py`)

| Skin | Row | Skin (ch 1, new) | Trousers (ch 0) | Headband (ch 2, new) |
|---|---|---|---|---|
| rob_zombie_a | Infected Dead 772 | #4b4639 (arm #504236, face #54483d) | #1a1613 (#181411), contrast 0.9 | skin |
| rob_zombie_b | Putrid Walker 773 | #9c96a2 (arm #a29ba2) | #2f2522, contrast 0.9 | skin |

## Rise clip (§4.7)

`Rise` = the base's Death (Mixamo Standing React Death Backward, retargeted and floor-passed in `mm7_m438_claude`)
played backwards by `rise_of_baa/scripts/reverse_clip.py` (no Blender; keys are Death's own poses, re-timed): the
getting-up span (source 1.1-2.15 s) slowed 1.8× with 0.15 s blends, last pose held 0.2 s; 4.79 s. It starts in the
Dead pose (lying, settled), twitches (the landing bounces reversed), sits up, stands and staggers upright, ending in
Death's first pose (upright, near Standing). Library search first: `build_anim_index.py find` lists Mixamo "Zombie
Stand Up" (4 copies, tier discard: transition); they would need a retarget onto this rig, whose work blends are not
kept, so the reversed Death was the cheaper library route. Its floor and arm clearance are Death's.

## Build (`scripts/build.sh`)

`xeen_tiers.py` (`spec_zombie.json`) → `add_region.py` skin (`body_zombie_skin.json`: hue 25-120, sat ≤ 0.5,
outside ch 0) → headband (`body_zombie_headband.json`: ch 0 inside the head box) → `reverse_clip.py` → 
`export/rob_zombie.glb` → preview.

## Gates (2026-12-10)

- LOD0 7,407 triangles (unchanged); regions cover 87 % of the front silhouette.
- `check_winding.py`: 0 inverted. `clips_unchanged.py --added=Rise`: 11 clips, 1,881 channels, skin and 8 primitives
  byte-identical; Rise is the only new clip.
- Viewer `review/viewer/` (`rob_review_viewer.py zombie`), `check_viewer.mjs` exit 0 (2 tiers, 24 switches).
- Shots read: `review/shots/`, sheets `review/shots_sheet_{a,b}.png` (Standing, Walking, Attack, Hit, Death, Rise
  at 1.6/2.6/3.4 s, head); `review/tiers_vs_maestro.png`.

## Installed (2026-12-10)

- `python3 tools/install_model.py level_generation/creatures/rob_zombie_claude/export/rob_zombie.glb --engine` (through `rise_of_baa/scripts/install_t_batch.sh` and heavyslot).
- Source `assets_source/engine/models/rob_zombie.glb` sha256 `edef0f088f3d4d604991b53814e5c8ffe61a93dc8ab6289b4a3bd819f5720126` (= export); cooked `assets_dev/engine/models/rob_zombie.glb` sha256 `7695755c8b7f4a792af89be54b6f3afa6aabaab57dc9726fc59ce450bbba6a5c`.
- Tiers A and B only. Tier C (Plague Zombie): the user chose parts + repaint (shirt, helmet, boot, pickaxe prop with a socket, Meshy repaint of C); rob_zombie is reinstalled when C is done.
- Draft binding: `rise_of_baa/bindings_draft.yml`, block `L8 zombie` (`scripts/bindings_l8.py`: the base's binding, Rise of Baa MonList height and radius). Not bound in any actors.yml yet.
- `openyamm --headless-validate-actor-models --all-worlds`: 1,378 descriptors on 416 models, 0 refused (no complaint about the unbound model).
- Review viewer rebuilt from the engine source; `check_viewer.mjs` exit 0 on it and on the composite.

## Earlier T review notes

- Plague Zombie (774): decision `zombie_c`.
- MM7's white rope belt stays (Maestro: a red belt); B's head shows a faint outline where the headband was.
- Putrid Walker's cleaver and bone peg leg are not carried over (parts).

## Tier C (Plague Zombie, 774; Maestro xm1231), 2026-12-11

Separate model, not a variant of `rob_zombie.glb`. Everything is in `tier_c/` (scripts in `tier_c/scripts/`).

- Exports: `tier_c/export/rob_plague_zombie.glb` (sha256 `08c2a53e…a4f8`, one skin, KHR variant `rob_zombie_c`, 12
  clips = the base's 11 + Rise) and `tier_c/export/rob_plague_zombie_pickaxe.glb` (sha256 `ad4023b1…a988`), authored in
  the space of the new `Sword_R` socket (joint under `B_R_Hand`, the mirrored `Sword`).
- Triangles: LOD0 10,983 (body 6,205, head 2,138, parts 2,640: helmet 864, goggles 264, strap 288, boot 1,224);
  LOD1/2/3 5,621 / 2,745 / 1,371 (`lod1_seam_loop.sh`, ladder `rob_plague_zombie_20261210_235528` r25_12 accepted,
  33 LOD1 faces still off their charts, worst 0.66 texel). Pickaxe 516 / 256 / 160 / 122.
- Geometry: shirt = a shell from the body's shirt faces (`shirt_faces.py`, `build_shell.py`: 5 mm, flaring to 21 mm at
  sleeves and hem, lip back to the body; the torso under it removed). Helmet and goggles rigid on `B_Head`, boot on the
  left foot with its top on the trouser seam (0.435 m) (`build_parts.py`). Right forearm and hand mirrored from the left
  with mirrored finger rests and inverse binds (`rig_c.py`).
- Clips (`build_c.sh v5`, `CARRY=Walking=0.2,Walk2=0.2,Fidget=0.5,Running=0.3,Jog=0.3,Sprint=0.3 WRIST=-0.4,-0.55,0.73
  FRAC=0.8`): Attack = the base Attack mirrored onto the right arm (fingers keep their own channels), blow at 0.95 s.
  Every other clip: a constant wrist turn (56°, 80 % in the wrist, the rest a 11° tilt of the pickaxe in the fist) so
  the head hangs forward-down and out as in Maestro's stand; in the walks and Fidget the right arm partly keeps
  Standing's pose (carry) instead of swinging. Finger curls solved to 2 mm off the haft (`grip_c.py`; thumb at its
  bound, 7 mm). Arm clearance (`arm_clear_c.py`) and pickaxe clearance (`prop_clear_c.py`, wrist lift up to 19° in
  Death, 8° in Walking). Rise = Death reversed (`reverse_clip.py --slow 1.1:2.15:1.8 --hold-end 0.2`).
- Paint: Meshy retexture of the body at 4K (task `01a261e6-9945-75b2-86bb-1fd4dd9f07e4`), helmet
  (`01a261fd-04e8-7578-9f46-dd1ca68f0f75`) and boot (`01a261fd-19a6-77d9-aa03-fde9f4a875e7`) with the part masters as
  style references: 30 credits. Requests in `tier_c/requests/`, downloads in `meshy/retexture_*_c_v1/`. Head = the
  base head set graded (no job). Pickaxe textured from its HD master (`build_pickaxe.py`).

### Gates (`tier_c/review/gates/`)

- `check_winding`: 0 inverted closed parts on the model and on the pickaxe.
- `texture_quality` (`texture_quality_export.json`): parts 66.5 % atlas, spread 1.15, stretch 1.20, fragments 0.1 %;
  pickaxe 67.8 %, 1.30, 1.45, 0 %; body 62.2 %, 1.15, 1.21, 0.8 %: the layout measured 75.3 % alone; the mirrored right
  forearm and hand reuse the left's texels (uv sum 66.3 %) and the torso under the shirt is gone. Head = base head set.
- Arm and hand gate at 96 fps (`arm_hand_v5.json`, 15 chains a hand): hands and forearms 0 cm into the body in every
  clip but Sprint's left forearm, 1.2 cm on frame 1 (base 0.5 cm). Finger stretch as the base (p99 1.29-1.36).
- `gates_c.py` at 96 fps (`gates_c_v5.json`): pickaxe never below the floor (Death 0.3 cm as it lies down); pickaxe in
  the body ≤ 0.4 cm except two single 96 fps frames of Walking (2.5 cm at 0.22 s, 1.6 cm at 1.19 s, against the right
  calf's exposed bones, 0 on the frames around). Helmet poke 0. Boot poke 0 in the listed clips (Running 0.8, Jog and
  Sprint 0.6 cm). Soles: boot 0.0-1.0 cm in Standing (base left foot 0.0-1.1), Walking minimum -1.4 cm (base -0.5).
- Shots read: `tier_c/review/shots/` (`all_a.png`, `all_b.png`, per-clip `*_sheet.png`, `closeups_all.png`,
  `dead_wide_sheet.png`, `head_vs_base.png`); comparison `tier_c/review/vs_maestro.png`.

### Differences from Maestro

- Attack is a horizontal slash (the base Attack mirrored, L8's choice); Maestro chops overhead.
- Pickaxe head is the HD master's pick-and-adze, not Maestro's flat axe-like head.
- The right shin keeps the base's exposed red bones (Maestro: a bare grey leg); both forearms keep the base's red
  wrist paint; light cheek and shoulder facets come from the base mesh (`head_vs_base.png`).
- The boot top sits on the trouser seam (0.435 m), about 10 cm higher than Maestro's mid-calf boot; the boot is black
  leather where Maestro's is brown.
- Trousers are the repaint's dark brown-black with tears (Maestro: tan with dark blotches); the helmet is dark steel
  with the master's goggles (Maestro: a plain bright dome).
- Walk2, Running, Jog and Sprint stay as spare clips.

### Overhead chop trial (2026-12-11, not adopted)

**Donor and setup.** Mixamo "Standing Melee Attack Downward" (`mx/standing_melee_attack_downward_271b28`). It strikes
right-handed, so no mirror was needed. Conversion: `tier_c/scripts/fbx_to_glb.py` → `tier_c/donor/mx_downward.glb`.
Retarget: `audit_mm678_20261111/fixes/attack_tools/donor_attack.py` with `tier_c/donor/chop_v2.json`:
- mixamorig → B_* map;
- feet planted, legs 20 %, travel 0.5, length 2.2 s;
- donor turned 27° so the blow lands in front.

**What worked.** The body reads as an overhead chop. The blow comes at 1.10 s, with the pickaxe head lowest, 2 cm off
the floor, in front of the right foot. At 96 fps the pickaxe is 0.22 cm into the body and 0 into the floor; boot,
helmet and shirt poke are 0; hands and forearms are 0 cm into the body. The other clips are unchanged.

**The failure: the wrist.**
- The donor's hand change lands on top of Standing's 45° pickaxe-hanging wrist turn. As retargeted, the hand twists
  about 130° against the forearm, and the haft points sideways.
- A hand post-rotation fix (`tier_c/scripts/chop_hand.py`): `arm_hand_gate` reports the wrist at 179.7° (bend up to
  137°) and finger stretch at 1.89 (slash 1.67). The hand folds back over the wrist at 0.4 s and 1.7 s.
- A twist-only fix: the bend stays at or under about 85°, but the twist nears 180° (candy-wrap), and the haft is still
  55° off at the top of the swing.

**Proposed fix (about 2-3 h, not started).** Either solve the hand per key so the haft follows a target path within the
wrist limits, with the roll taken by the forearm twist bones and the elbow, or rebuild the Attack from a target without
Standing's wrist turn and blend the hand in and out.

**Files.**
- Donor and jobs: `tier_c/donor/`.
- Trial builds: `tier_c/work/v6_*`.
- Gates: `tier_c/review/gates/{gates_c_v6,arm_hand_v6}.json`.
- Shots: `tier_c/review/shots/chop_sheet.png`, `chop_wrist_sheet.png`, `tier_c/review/vs_maestro_chop_trial.png`.
- Scripts: `tier_c/scripts/{donor_probe.py,wrist_trace.py,attack_shots.sh}`.

The slash export (`work/export_slash_v5/`, same hashes as `tier_c/export/`) stays installed.

### Earlier T review notes

- Install (`tools/install_model.py` for both GLBs) and bindings (actors.yml attachment on `Sword_R`), by L8.

### Tier C installed (2026-12-11, lane L8)

- `python3 tools/install_model.py level_generation/creatures/rob_zombie_claude/tier_c/export/rob_plague_zombie.glb --engine` and the same for `rob_plague_zombie_pickaxe.glb` (`rise_of_baa/scripts/install_plague_zombie.sh`, through heavyslot). `rob_zombie.glb` (A/B) is unchanged.
- Sources equal the exports: `assets_source/engine/models/rob_plague_zombie.glb` sha256 `08c2a53e2f18b5a58cf2a053d66c9e28311fc6a83efade0f2c8281bb2fa1a4f8`, `rob_plague_zombie_pickaxe.glb` `ad4023b174c11a4960f856919c9932bd72142ea6fdae7be15c4a78683a86a988`.
- Draft binding: `rise_of_baa/bindings_draft.yml`, block `L8 zombie`, descriptor Plague Zombie (774): model `engine/models/rob_plague_zombie.glb`, skin `rob_zombie_c`, pickaxe on `Sword_R`, no forearm; the base binding walks with Walk2 and runs with Jog (pickaxe gate 0.3 cm in Walk2; boot 0.6 cm in Jog).
- Review viewer `review/viewer/` shows A, B and C (C from its own model, the pickaxe merged on `Sword_R` by `rise_of_baa/scripts/rob_review_viewer.py`); `check_viewer.mjs` exit 0 (3 tiers, 36 switches); shots `review/shots_sheet_c.png`.

## Grip check (2026-12-11, lane rob_grip_check; installed 2026-12-11)

- Installed pickaxe: haft in the palm channel, nothing over the back of the hand, but the fist half open (ring and
  little 95 and 86 deg round the haft at Attack 0.95 s, thumb 8.5 mm off).
- First fix `work/grip/fist_v6.glb` was rejected by the coordinator: the haft (4.1 cm thick) still lay across the
  base of the fingers. Clip keys were not the cause: every clip's finger keys equal the solved pose (0.0 deg).
  The zombie's fingers (ring 6.5 cm, little 5.8 cm) cannot close round a 2.05 cm radius haft.
- Candidate `work/grip/fist_v13.glb` with `work/grip/pickaxe_thin70.glb`: haft thinned to 0.7x (radius ~1.45 cm)
  from the butt to 0.16 m and tapered back to full by 0.29 m (`rise_of_baa/scripts/prop_thin_rob.py`, all LODs, UVs
  kept); `fist_solve_rob.py --place --wrap` (haft 1.2 cm deeper in the palm, each phalanx bone curled round it);
  `prop_floor_rob.py --mode rotate` turns the pickaxe about the grip by at most 1.25 deg in Death and Rise (0.75 deg
  in Dead) so it rests on the floor.
- Gates: `grip_gate_rob.py` PASS on every clip; L7 back excess 0 mm on every frame, wraps index 190-194, middle
  197-198, ring 145, little 118-119 deg, thumb 0-0.5 mm; `gates_c.py`: pickaxe 0 cm into the body and 0 cm under the
  floor in every clip (before: Walking 2.5 cm body, Death 0.3 cm floor). Arm/hand gate unchanged.
- Review: `review/grip_check/attack_check/Attack_0.950_panel.png` (measured wrap printed),
  `before_after_world.png`, `before_after_handframe.png`, `before_after_l7.png`, `viewer/` (`check_viewer.mjs`
  exit 0). Runner: `work/grip/after_v13.sh`.
- Installed on the coordinator's "install" (`rise_of_baa/scripts/install_zombie_grip.sh`: `tools/install_model.py
  --engine` through `install_plague_zombie.sh`): `rob_plague_zombie.glb` = fist_v13, sha256 `9da4e6645a1b…`;
  `rob_plague_zombie_pickaxe.glb` = the thinned haft, sha256 `9eb6e9c281c3…`; the `tier_c/export/` files match
  assets_source. Old exports kept as `work/grip/rob_plague_zombie_export_before_grip.glb` and
  `work/grip/rob_plague_zombie_pickaxe_export_before_grip.glb`. Actor model validation 1378 descriptors, 0 refused
  (`work/grip/validate_actor_models.log`); review viewer rebuilt from the engine copy, `check_viewer.mjs` exit 0
  (36 switches, none failed, `work/grip/check_viewer_installed.json`); `check_composite.mjs` exit 0
  (`work/grip/check_composite.json`).

## Grip fix, A and B club (2026-12-11, grip lane; installed)

- Audit (`rise_of_baa/grip_audit_20261211.md`): A and B hold MM7's severed forearm (`mm7_m438_forearm.glb`) as a
  club in the left hand; the grip was 3.2 cm in radius, too thick for these fingers, and the fingers stood spread
  round it in Attack.
- Club: a Rise of Baa copy thinned to 0.65 where the hand holds it, `work/grip/forearm_thin0.65.glb`
  (`work/grip/thin_forearm.sh 0.65`: `rise_of_baa/scripts/prop_thin_rob.py`, full thinning from s -0.035 to +0.080
  round the palm channel, back to full size by -0.070 and +0.115). 0.5 read as an hourglass pinch at viewer
  distance; 0.65 still reads as a severed forearm (`rise_of_baa/grip_audit/fixes/zombie_ab_v5_far_sheet.png`).
  MM7's own forearm stays unchanged for MM7 and Xeen.
- Fist `work/grip/fist_ab_v5.glb` (`work/grip/solve_v56.sh`): `fist_solve_rob.py --near-hand 0.06 --radius 0.020
  --grip -0.04,0.04 --place --centre --wrap --pack --thumb-min-flex 10` round the thinned club.
- Gate `grip_audit_gate.py`: offset 0.61 cm, depth -2.31, wraps index 157, middle 146, ring 100 deg, thumb 0.58 cm;
  sink 0.83 cm against 0.8 in every frame (the fist is constant), accepted by the coordinator ("accept a little
  sink"). Arm and hand gate: hand and forearm 0 cm, finger stretch lower (Attack [1.35, 1.7] to [1.12, 1.51]).
- The open hand in the Attack shots is the club's own severed hand; the zombie's fingers are curled round the club
  (`rise_of_baa/grip_audit/fixes/zombie_ab_v5_attack0.9_club_vs_noclub.png`,
  `zombie_ab_v5_contact_club_vs_noclub.png`). Before and after: `zombie_ab_before_sheet.png`,
  `zombie_ab_v5_mid_sheet.png`, `zombie_ab_v5_far_sheet.png` in the same folder.
- Bindings: `rise_of_baa/bindings_draft.yml`, Infected Dead (772) and Putrid Walker (773) now attach
  `engine/models/rob_zombie_forearm.glb` (backup `rise_of_baa/grip_audit/fixes/bindings_draft_before_zombie_forearm.yml`);
  `rise_of_baa/viewer/families.json` gives tiers A and B that prop (backup `families_before_zombie_prop.json`).
- Installed with `rise_of_baa/grip_audit/fixes/install_zombie_ab.sh` (`install_grip_fix.sh zombie`,
  `tools/install_model.py --engine`): `rob_zombie.glb` = fist_ab_v5, sha256 `51450853ff02…` in `export/` and
  `assets_source/engine/models/`; `rob_zombie_forearm.glb` = forearm_thin0.65, sha256 `5b7788b795d2…` in both;
  old export kept as `work/grip/rob_zombie_export_before_grip.glb`. Actor validation 1378 descriptors, 0 refused;
  viewer rebuilt, `check_viewer` 36 switches 0 failed; `check_composite` exit 0. Log `work/grip/install_ab.log`.

## T2R preparation for tiers A and B (2026-12-12, lane B3)

- Scope: `rob_zombie.glb` (A, B). `rob_plague_zombie` (tier C) stays as installed; the forearm attachment stays.
- T exports backed up in `work/before_t2r/` (`SHA256SUMS`: rob_zombie `51450853`, rob_zombie_forearm `5b7788b7`). The T
  export differs from the base `mm7_m438` in nodes and clips (grip-fix fist, Rise clip; LOD0 mesh equal), so the T
  export is the texpass source (`work/before_texpass/mm7_m438.glb`). Before sheet: `review/before_t2r/before_sheet.png`.
- Base layout: 52.9 % atlas (2080x1024), 10.8 % fragments, stretch p90 2.12.
- Body `work/uv_rob1.npz` (texpass.json, 2048): 71.9 % / 0.2 % fragments / stretch p90 1.19; AO `textures/tp_ao_2k.png`.
- Head set: head primitive split by `rise_of_baa/scripts/l6_head_split.py` with `scripts/head_split.json` (2228 tris,
  21 seam edges at y 1.45-1.49; `review/head_split_selection.png`). Layout `work/uv_head3.npz` (texpass_head.json,
  1024, partuv_threshold 1.1): 74.5 % / 0 % / 1.21 / spread 1.14, 20 charts; uv_head1/2 (64.1/64.0 %) superseded.
  Head AO `textures/tp_head_ao_1k.png` re-baked on uv_head3 (the uv_head1 bake moved to `work/`). `work/uv_head1.npz`
  is now a byte copy of uv_head3 (the shared scripts read uv_head1; the old run is in `work/rejected_layouts/`).
- Requests (masters re-checked against `creature_3d_progress.json`, all equal): `requests/retexture_body_{a,b}.json` on
  `texturing/uv_rob1_body_upload.glb` (`7e98980c`); `requests/retexture_head_{a,b}.json` on
  `texturing/uv_head3_body_upload.glb` (`ed1ef6ed`). 4 jobs, 40 credits from the shared B3 budget.

## T2R build (2026-12-12, lane B3, initial candidate)

- Paid: 4 jobs (body A, B; head A, B), 40 credits (`LEDGER.md`). Composed by `scripts/b3_compose_all.sh` (l6_compose.py
  body 2K, l6_compose_head.py head 1K, seam matched to the same tier's body paint).
- Variants: the T export carried m438_a/b/c and rob_zombie_a/b; `scripts/b3_variants.py` normalises the texpass source to
  [rob_zombie_a, rob_zombie_b] with materials Zombie_A/B[_LODn] (`work/before_texpass/mm7_m438.glb`; the T export as it
  was kept as `mm7_m438_t5variants.glb`, `51450853`). The bindings name only rob_zombie_a/b.
- Regions: each tier is its own paint, so `scripts/b3_regions_{a,b}.json` hold one identity region (the dark trousers),
  a handle for a trousers shift against Maestro; the head mask is empty (`scripts/b3_head_rules.py` writes
  `tier_regions.json` for the head scripts and `head_split.json` head_regions []).
- Build: `B3_REGIONS="scripts/b3_regions_a.json scripts/b3_regions_b.json" b3_build.sh zombie "a b" a b b a b b`, then
  `b3_candidate.sh zombie`. The forearm attachment (`rob_zombie_forearm.glb`) and `rob_plague_zombie` are untouched.

## Installed repaint (2026-12-13, lane B3)

The four earlier paints cover the two bodies and two heads (40 credits). Recompose with
`scripts/b3_compose_all.sh` before `scripts/b3_rebuild.sh`. The last composition step,
`scripts/b3_neck_and_ribs.py`, softens the rib highlights and restores the dark red recesses on A.
On B it fades the body paint into the lower edge of the head over 3 cm. The shared camera keeps the
split head in frame. Tier A's flesh grade (value ×0.72) applies to both the body and head.
The body uses 64.4% of its atlas after splitting the head, down from 71.9% on the submitted texture
layout. The separate head uses 74.5%. The existing UV layouts were retained to preserve the paints.
Tier C and the held forearm are separate assets and stay unchanged. The inherited Rise clip still has
the STEP timestamp repeated at zero. See `rise_of_baa/handoff_20261212/ANIM_TIMES.md`.

Accepted source `assets_source/engine/models/rob_zombie.glb` matches the project export.
SHA-256 `6dc4866a771aa3df645f7522e9fc6cb8fa011e7629c95f11fd1aba6f2dc5e0c2`.

- The LOD0 positions, weights, joints, triangles and clips match the original in `work/before_t2r/`.
  The UV changes split vertices, so the mesh byte comparison differs. See `review/gates/final/`.
- Far LOD repair selected `r25_12`. No escaping faces at LOD0, LOD2 or LOD3.
  The final LOD1 UV fit clears every chart escape. Compare the original and revised LOD1 in `work/t2r_lod1/`. The fitter in `rise_of_baa/lanes/b2/b2_lod1.py` runs after far repair. It preserves the ordered triangles, positions, normals, joints, weights and all texture images.
- Winding, desktop and Android cooks, stale texture checks, engine validation (1382 descriptors on 420 models, 0 refused)
  and 36 installed viewer switches passed. Receipts in
  `rob_skeleton_claude/work/install_batch.OJADIhNU` relative to `level_generation/creatures/`.
- Review images in `review/tiers_vs_maestro.png` and `review/t2r/`. Composite viewer
  `rise_of_baa/viewer/index.html#zombie`.
