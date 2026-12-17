# rob_imp, N route (lane L3, Rise of Baa)

The Imp (RoB monster 679, Maestro sprite set `xm1076`) as an N model: a squat, hunched, heavy-limbed winged gargoyle
with a snout and a tail. Everything of this route lives in `n/`. L8's superseded T candidate in the project root
(`README.md`, `export/`, `work/`, `review/`, `spec_imp.json`, `body_imp_*.json`) is left as it was.

## Route and why

- **The Imp flies.** RoB `MONSTERS.txt` row 679: Fly Y, Aggress, Fire Bolt (E, 4, 20 %), special
  "explode, 2D5, earth". Maestro's walk frames are flight (legs dangling, wings beating), the fidget is an orb
  gesture and the death falls. The engine's flier convention (mm6_wdm, mm6_gar bindings) plays the flight loop as
  standing, walking and running.
- **Donor: Legends of Might and Magic GARGOYLE** (`reference/legends_of_mm`, `MODELS.REZ` -> `GARGOYLE.abc`, converted
  with `tools/mm9_import_discovery/convert_abc_model.py`, `scripts/convert_lomm.sh`). It is the only candidate with
  authored wing clips on a heavy biped: Bip01 body, two 9-bone wing chains (wing arm, wrist, finger, three trailing
  edge levers) and flight clips (Standair hover, Flap, Fidgetair1, HAttackair1/2, Winceair1/2, DieAir1/2 with
  FallDown1/2). The other candidates did not fit: MM9 IMP is a trident humanoid without wings or tail (its attacks
  are trident attacks); MM9 WINGEDMUTANT's wings are its arms.
- **Mesh:** Meshy Smart Topology (`imp_smart_v1`, meshy-t2, 5 credits) from `references_hd/00_three_quarter.png`
  (alpha clamped, RGB under transparency zeroed: `scripts/prep_uploads.py`), cleaned and scaled to the donor's
  stand height (`scripts/clean_imp.py`), reduced 15,899 -> 11,029 triangles with the head, hands and claws protected
  (`scripts/reduce_imp.py`).
- **Rig (own bind pose on the donor skeleton):** `scripts/fit_imp.py` starts from the donor's Stand pose at 0 s and
  re-aims every bone at joints measured on our mesh (`fit_v2.json`); `scripts/rig_imp.py` makes the Blender armature,
  bone heat (a voxel proxy where heat fails on the thin membranes), our own tail chain Tail1..6 (the gargoyle has no
  tail), hands and feet rigid past wrist and ankle, loose pieces (teeth, eyes, crest spikes) on the skin under
  them; `scripts/reskel.py` writes the fitted skeleton and inverse binds into the GLB without Blender.
- **Clips:** `scripts/clips_imp.py` (after the Horned Demon's `clips_mm9.py`): body bones take the donor's rotation
  away from its Stand pose on top of our bind pose (rest offset), the wing bones take the donor's rotations as they
  are (the membrane follows the donor's wing geometry), the pelvis and scene root carry the donor's translation
  scaled by leg length. Then `scripts/tail_keys.py` (lagged follow-through, floor clearance) and the flier floor rule
  (`floor_fix.py --hover`, the corpse grounded).

Roles: Standing = Standair, Walking = Flap (bound as walking and running), Fidget = Fidgetair1,
AttackMelee = HAttackair1, AttackRanged (Fire Bolt) = HAttackair2, Hit = Winceair1, Hit2 = Winceair2,
Death = DieAir1 + FallDown1, Dead = its last pose, Death2 = DieAir2 + FallDown2.

## Candidate (2026-12-11, viewer r8)

Build: `scripts/build_rig.sh v4` (CLEAN=uv_v2, no spine core, no torso smoothing), then `scripts/round.sh <tag>`
(compose -> `scripts/build_runtime.sh v4` -> viewer GLB, manifest, check_viewer, shots) and `scripts/gates.sh`.

- **Mesh and LODs:** LOD0 11,029 triangles (budget ceiling 15k; wings, horns and claws need it), LODs 5,512 / 1,963 /
  630 with shadow LODs tucked inside (`shrink_shadow_lods.py`). Winding 0 inverted, bone stretching 0.
- **UVs and paint:** `uv_atlas.py` (PartUV, sparrow): body 2K atlas 66.1 %, head 1K 70.4 %, stretch p90 1.19 / 1.23.
  Meshy retexture at 4K (meshy-7, multiview 01 front, 03 left, 02 back, 04 right; masters with alpha clamped and RGB
  zeroed under transparency), downsampled once, `grade_basecolor.py`, gutter fill last.
- **Grade toward Maestro (`scripts/compose_imp.py`):** Maestro's frames are the colour authority (skin rgb 72,20,12
  at luminance 0.016, legs 30 % darker, membrane orange-red 124,38,14, horns and claws brown). Until r9 the pebbled
  scale pattern and painted veins were smoothed out of the skin colour and Meshy's normal map was low-passed; the
  texture polish (below, installed 2026-12-11) keeps them. Classes from
  colour where they belong (membrane on the wings and tail, horn and claw on the head, hands, feet and wing tips) and
  from mesh parts (part 5 teeth, part 6 the dorsal crest spikes, which Meshy painted pale beige). Neck seam: head
  texels within 5 cm of the head/body boundary take the body paint. One tier `imp_a` (region mask: skin, membrane,
  horn; ramps fitted on body and head together, p95 error under 2 of 255). Material classes -> ORM.
- **Hands (`scripts/hand_clear.py`):** the donor's thin-limbed gargoyle brings the hands down onto our bulkier legs;
  AttackRanged (left hand 5.9 cm into the raised thigh) and Hit2 (left hand into the foot) are cleared on the
  UpperArm keys, low-passed, rescaled to the contact peak. In Fidget the right claws went 3.1 cm into the folded right
  wing membrane (t 0.90-0.96 s); the wing root `Xwa01` turns away from the hand instead (`bone=Xwa01,-`, one pass at
  gain 5: a smooth bell up to 14 deg over 0.77-1.1 s; more passes oscillate). Moving the arm at gain 1.6 did not clear
  it.

## Gates (r8; the paint is r7's, r8 adds the Fidget wing fix)

- check_viewer: exit 0, every clip, no console errors. Viewer shots read: `review/r7_*.png`, `review/r8_fidget.png`.
  r8 was built in `review/viewer_stage/` and swapped into the live viewer with atomic renames
  (`scripts/stage_round.sh`, `scripts/promote_stage.sh`).
- Arm and hand gate (every clip, 48 fps): clean; worst a 0.9 cm graze of the right claws on the wing in Fidget (no
  frame over 1 cm).
- motion_audit against the donor's own clips (`work/donor_roles.glb`, the gargoyle on its own body; there is no MM9
  body for the Imp): motion ratio Standing 1.07, Walking (Flap) 1.16, Fidget 1.16, **AttackMelee 1.14**,
  **AttackRanged 1.05**, Hit 1.13, Hit2 1.22. Worst region beyond Standing: spine, Hit2 +34 % (47.7 % absolute;
  the donor's own Hit2 spine is 35.2 % absolute, +18 beyond its Standing), Fidget +22 %, AttackMelee +14 %. The
  viewer shows the Hit2 arch and the Fidget torso clean; torso weight smoothing (8 and 20 iterations) and a spine
  core both made other regions worse and are off. The membrane bones (Xpiv*, Xwa/Xwb) fall in motion_audit's
  "other" region (63.7 % bad in every clip including Standing; a thin membrane always reads as stretched there).
- Floor (`scripts/floor_check.py`, flier rule): living clips' lowest point 0 at Fidget and Hit (hover baked by
  `floor_fix.py --hover`), corpse on the floor (Dead lowest 0).
- texture_quality: atlas 66.1 % / 70.4 %. reduction_uv_audit: LOD0 0 escapes, LOD1 10 body / 3 head, LOD2 212 / 57,
  LOD3 147 / 49 (colour error max 6.7 of 255, under the 8 that would show).
- run_gates (`review/gates/run/gates.md`): FAIL 709 over all LODs (715 at r7), 92 on LOD0 colour: the donor clip's elbow plane
  and hyperextension, wrist roll and finger rotation steps (HAttackair1, Fidgetair1) and the rest-sole checks on the
  dangling flier feet. The donor run with the same config (`review/gates/run_donor/`) fails 923 (its multi-mesh
  file is not comparable line by line).
- Detached parts, winding, bone lengths: clean.

## Open

- Spine deformation in Hit2 and Fidget above the 12 % target (partly the donor's own).
- The 1K head set was painted from head crops of the four masters (`scripts/head_crops.py`); there is no separate
  head turnaround for the Imp.

## Installed (2026-12-11)

The user approved r8; r9 is r8 with the orange arm specks out of the paint (the membrane class on zone-0 faces only
within 8 cm of a wing-bone face) and was installed:
`python3 tools/install_model.py n/export/rob_imp.glb --engine`.
- Source `assets_source/engine/models/rob_imp.glb`, sha256 508f0fe0aabe7dbaa669606b2fa8b2954ad4373156d3bdbd87dae6c49a622f1f
  (= `n/export/rob_imp.glb`); cooked `assets_dev/engine/models/rob_imp.glb`, sha256 14ae16c9....
- Draft binding: block "L3 imp" in `rise_of_baa/bindings_draft.yml` (descriptor Imp, monster 679, skin `imp_a`,
  scale 46.5 from Maestro's frame height times its SFT scale (30000/65536; the first draft, 61, missed the SFT scales), MonList height 47 / radius 128, impact 0.442 s,
  Fire Bolt from the left hand).
- `--headless-validate-actor-models --all-worlds`: 1378 descriptors, 0 refused (the draft binding is not live yet).
- Viewer r9 swapped in atomically (`scripts/stage_round.sh`, `scripts/promote_stage.sh`); check_viewer exit 0.
- The composite viewer's Imp row is still L8's superseded T row (`dir rob_imp_claude`); the N row needs
  `dir rob_imp_claude/n`, stem `rob_imp`, skin `imp_a`, default clip Standing.

## Texture polish (installed 2026-12-11, rob_POLISH)

The user found r9 plain (a smooth, flat dark-red body). The masters and Meshy's 4K paint are rich; the compose had
flattened them. `scripts/compose_imp.py --stage final` now builds each class (skin, membrane, horn) from the paint
and the bakes, with the parameters in `polish/rich.json`:

- Base colour: x = gain · log2(paint luminance) + form · (3-16 texel band) + ao · log2(AO 4 cm) + ao_wide · log2(AO
  15 cm, `polish/ao_wide_*.png`) + cav · cavity (from Meshy's normal), re-centred on the class median, which goes to
  Maestro's value plus `exposure` stops. Hue runs shadow → mid → high over ±`span` stops, mixed with a share of the
  paint's own hue. Pebbled hide, veins and wrinkles stay; the membrane is orange-red with its veins.
- Normal: Meshy's at full strength (x3) plus a detail normal from the paint (sigma 2.5); relief p90 0.32, so the
  cook's `rob_imp.cook.yml` (`normal_relief`) leaves it at x1.0.
- Membrane blots: Meshy painted near-black blots into the wing skin, and the one under the wing tip lies on a fold
  the AO bake also sees as occluded (r9's dark rectangle at the wing tip). Enclosed dark patches, and the ones listed
  in `rich.json` `membrane_blots` (found with `polish/scripts/debug_uv.sh`, hue-banded UV renders), become membrane;
  paint, AO and cavity there are filled from the membrane round them, with the paint's detail copied from the
  nearest offset that lands on clean membrane.
- Region mask and the `imp_a` ramps refit as before (one tier); the 1K head set is composed the same way.

Iteration: `polish/scripts/polish_round.sh <tag> --preview` (compose, gutter fill, the images swapped into the last
built GLB by `polish/scripts/preview_glb.py`, no Blender) into `review/viewer_stage/`; `polish/scripts/final_round.sh
<tag>` builds the candidate with `build_runtime.sh v4` and runs `gates.sh`. Rendered numbers (`polish/scripts/
contrast_stats.py`, three-quarter / front): median luminance 0.0129 / 0.0207 (r9 0.0131 / 0.0213, Maestro's value
kept), local contrast band 0.36 / 0.33 (r9 0.26 / 0.20; HD master 0.36), form band 0.67 / 0.69 (r9 0.59 / 0.58).

- Installed with `polish/scripts/install_polish.sh`: source `assets_source/engine/models/rob_imp.glb` sha256
  ad9f48517b3109d20c07a5f8f4f4a90f042bc77dc5e043bbf42dba38f0f9d991 (= `n/export/rob_imp.glb`, round p8); meshes, UVs
  and indices of every LOD byte-equal to r9 (`work/before_polish/rob_imp_r9.glb`), only the six texture images
  differ. Cooked `assets_dev/engine/models/rob_imp.glb` sha256 19442124....
- Gates as r9: texture_quality 66.1 % / 70.4 %, winding 0, bones 0 stretching, reduction_uv and run_gates counts
  unchanged (709 FAIL over all LODs). Viewer p8 staged and promoted (`scripts/promote_stage.sh`), check_viewer exit 0.
- Sheet `review/polish_before_after.png` (r9, polish, HD master crops; Maestro xm1076 along the bottom). Backups of
  the r9 compose, textures and GLB in `work/before_polish/`.
- After the install: actor model validation (every world) 1378 descriptors on 416 models, 0 refused; check_viewer on
  `review/viewer/` exit 0; composite row republished (`polish/scripts/imp_row.py`, `rise_of_baa/scripts/
  publish_row.py imp`, picture `review/polish_stand.png`) and `check_composite.mjs` exit 0 (every family ready, no
  console errors; log `polish/install/check_composite.json`). Lease `engine:rob_imp` released.

## Audit fix lane F2 (2026-12-12): Maestro's face-down dead frame

REVIEW row 1 (the corpse lay on its back with both arms up). `scripts/corpse_fix.sh` (finish_runtime.sh runs it) writes
the keys of `scripts/corpse_fix_keys.json` (`rise_of_baa/scripts/corpse_fix.py solve` on the pre-fix export with
`scripts/corpse_fix_spec.json`): Dead pitched 180 deg over its head onto its front, flat, wings spread over the body;
Death eases into it from 0.3 to 1.2 s (the left arm from 0.6 s) and stays above the floor (death_lift at 96 Hz with
3 mm clearance; a roll about the spine swept a wing through the floor and hopped the body mid-fall). Export e5413dc6
(pre-fix in `work/corpse_fix/rob_imp_pre_corpse.glb`), idempotent. corpse_check PASS (torso 0.2 cm, legs 0.1 cm, pop
0); arm gate both hands 0 cm in Death and Dead; scripts/gates.sh the same 709 FAIL rows as before (elbow rows of the
base rig). Proof: `rise_of_baa/audit_20261212/imp/fix_F2/`. INSTALLED on the orchestrator's word: assets_source e5413dc6,
actor validation 0 refused, Android cook verify 0 problems, viewer rebuilt (check_viewer 10 switched, composite 0);
logs `work/install/`, the replaced source kept as `work/install/rob_imp_before_f2.glb`.
