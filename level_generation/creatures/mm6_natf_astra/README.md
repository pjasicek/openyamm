# mm6_natf, rebuilt by Astra under lead E (started 2026-12-26)

[Brief](../astra_prompts/mm6/B08_mm6_natf.md) · [Task and reviews](../opus_wave/lead_messages/mm6_natf.md) · [Batch rules](../opus_wave/BATCH5_NOTES.md)

| | |
|---|---|
| Codex session | `01a2b070-8a59-7d03-a24a-c0c1e927f487` (gpt-6.3-astra, xhigh), also in `work/session_id` |
| Rounds | `lead_briefs/s<n>.md` -> `astra_run_s<n>.log`, `astra_last_message_s<n>.md` started with `bash level_generation/creatures/opus_wave/astra_round.sh mm6_natf <n> <prompt file>` |
| State | INSTALLED 28 Dec 2026 on the user's word: body 3cbfe09f with far levels, shadows and rows; old weapon files removed where new ones replace them; back-up in work/before_install |
| Installed | no. Nothing goes into `assets_dev` or `assets_source` until the user says so |

## Claude round, last round: final candidate (newest)

State, numbers and remaining flaws: first section of HANDOFF.md. What was wrong and why: CLAUDE_FIXES.md Q9 to Q21. Install: `ready/INSTALL.md`. Pictures `review/claude/final/00..05_*`, gates `review/claude/final/gates/`.

Rebuild (everything heavy through `../opus_wave/lane_e.sh local <GB>`; `P` is this folder):

```sh
python3 $P/scripts/last_shape.py         # shape of the last round (last_shape.json), from work/last_in/; writes the rig without the helper joint
python3 $P/scripts/motion.py             # clips; NATF_ONLY="Attack Hit" makes only these
python3 $P/scripts/chest_joint.py        # helper joint of the breast piece, once after last_shape.py (it refuses a second pass)
python3 $P/scripts/export_clay.py        # export/
python3 $P/scripts/plume_paint.py; python3 $P/scripts/compose.py      # only after a change of the paint
python3 $P/scripts/export.py             # work/lod/ (LOD0, faces chosen in work/frozen/edit.npz)
# copy work/lod/{body,blade,shield}.glb to work/cand/ready/{mm6_natf,mm6_natf_blade_astra,mm6_natf_shield_astra}.glb, then
python3 $P/scripts/levels.py             # LOD1 to LOD3 and shadows (levels.json), 16 GB
bash $P/scripts/gates_final.sh; python3 $P/scripts/final_boards.py
python3 $P/scripts/release.py            # work/cand/ready -> ready/ with rows, INSTALL.md and checksums, in one go
```

The choice of LOD0 faces (`finish_faces.py`, `gear_faces.py`) is made again only when shape or clips change much; it needs `work/tmp/trial.sh` first.

## Claude round, STOP B2

The first section of HANDOFF.md holds the state, the rebuild and the next steps; pictures and gates are in `review/claude/stop_b2/`.

## Claude round, STOP B

Overview of the paint chain; numbers and pictures of STOP B. Valid: this section, the first section of HANDOFF.md, CLAUDE_FIXES.md. The STOP A2 section below stays valid for shape, rig and clips.

| | |
|---|---|
| Model | `ready/`: body 11,958 triangles, blade 701, shield 1,647, three looks through region masks and ramps, `actors_rows.patch`, `sha256.txt` |
| Paint | 100 painted pictures in `references_repaint/`, one part and one view each; atlases body 2048, head 1024, gear 2048 |
| Pictures | `review/claude/stop_b/01..12_*.png` (own renderer), `13..15_*.png` (game), `game_colour.txt`, `density.txt` |
| Gates | `review/claude/stop_b/gates/`, written by `scripts/gates_b.sh` |
| Before and after | `review/claude/fixes/P01..P05_*` |

Rebuild from the shape (`P` is this folder, everything through `../opus_wave/lane_e.sh`):

```sh
python3 $P/scripts/exposure_uv.py      # how open every triangle lies, over all poses
# unwrap and freeze: scripts/uv.py, scripts/freeze.py. New UVs make every bake and projection stale
bash $P/scripts/chain.sh bake          # bake, project, merge, compose, export to work/lod/
bash $P/scripts/candidate.sh           # work/lod/ -> ready/ with checksums
python3 $P/scripts/same_shape.py       # ready/ against export/: shape and clips must be identical
bash $P/scripts/gates_b.sh
python3 $P/scripts/stop_b_boards.py ready
bash $P/scripts/game.sh looks_day looks_dark sprite_day sprite_dark day dark fall_day fall_dark height
python3 $P/scripts/game_boards.py; python3 $P/scripts/game_colour.py
```

After a change of `scripts/paint_tune.json` only: `compose.py`, `export.py`, then from `candidate.sh` on.
`game.sh` needs the private copy of the game (`work/private_game`, deleted after STOP B); it makes a new one itself.

## Claude round, STOP A2

Valid now: this section, HANDOFF.md and CLAUDE_FIXES.md. Everything from "Before the Claude round" down is history.

| | |
|---|---|
| Model | `export/`: body 11,986 triangles, 76 joints, blade 896, shield 2,302, grey clay in part colours |
| Pictures | `review/claude/stop_a2/01..09_*.png` (five views beside the sprite, head from 1 m, sculpt, hands, details, shield, beside mm6_natm, corpse, heights beside the original), `film_*.jpg` (every clip) |
| Before and after | `review/claude/fixes/F01..F21_*` (before = Codex round), `G01..G11_*` (before = STOP A) |
| Gates | `review/claude/gates/`; `limbs.txt` thickness and heights, `bare_skin.txt` coverage, `face_free.txt` shield against face |
| Clips | lengths and events as before: Attack 28/30 s, hit .543 s, Cast .43 s. New: every clip starts and ends with the blade lowered as in Standing |
| Paint | nothing done. `ready/` is the old painted candidate of the Codex round |

Rebuild, always all steps in this order (about five minutes; `P` is this folder):

```sh
python3 $P/scripts/head.py          # face sculpt; its numbers are in face_data.py, face.json is written by it
bash $P/scripts/all.sh low          # skin_low.py, form.py, rig_mesh.py, motion.py, export_clay.py
bash $P/../opus_wave/lane_e.sh local 16 bash $P/scripts/stop_a.sh gates
bash $P/../opus_wave/lane_e.sh local 12 bash $P/scripts/stop_a.sh films
bash $P/../opus_wave/lane_e.sh local 12 bash $P/scripts/stop_a.sh sculpt
python3 $P/scripts/fix_pics.py
```

Without `low`, all.sh starts at rig_mesh.py: enough after a change of weights or clips.

New in this round: `plumes.py` (feathers and tufts), `reduce_hair.py` (hair mass), `face_free.py`, `bare.py`, `limbs.py` with
`sprite_limbs.json` (thickness and heights), `stop_a2_boards.py` (boards 07 to 09), `fix_pics.py` (`G` runs only the G pictures).

## Before the Claude round

Start with review/stop_b/game_tiers.png, game_face0.png and game_family.png. The gate tables, SHA-256
values, concerns and full picture index are in STOP_B.md. The final private height test passed. The private
copy and the 44 raw game frames were removed after inspection. The 47 STOP B sheets remain.

Earlier game captures are in `review/ingame/before*/`. The enlarged native bitmaps are in `review/lead_native/`.

## Round 5

| Area | State |
|---|---|
| Raw, earlier masters and bar | Reviewed. Five fresh unarmed design views in references_hd. |
| Shape | MPFB cage, forearm sockets and separate rigid props exported. 11,998 body triangles, 896 on the blade and 2,302 on the shield. |
| Detailed geometry | 2,390,912 triangles on the body, 28,160 on the blade and 279,712 on the shield. Rest-space sources in work. |
| Rig and clips | 76 joints, up to 4 influences. 10 role clips and two compatibility clips. Final checks in review/stop_b. |
| STOP A4 | Accepted with five corrections. [STOP_A.md](STOP_A.md) records the preceding round. The current clay boards reflect the corrections. |
| UVs, textures, LODs, package | Frozen in work/frozen. Body 11,998 / 4,000 / 1,600 / 900, four shadows, two rigid props with their own levels. 3 GLBs, actors_rows.patch and sha256.txt in ready. |

The bitmap rules out the older tunic, wrap and feathered hem. The new views capture the silhouette, hair,
arm asymmetry, collar, open hand, short lined hips and thigh pieces. Ignore invented seam work and extra gold trim.
Compare 20_head and 18_sculpt_face to the enlarged native head and stand in review/lead_native.
The profile views are useful for depth. Use the actual front and walk frames for the blade and shield.
On each tier, the band, armour, waist, thigh details, hanging panel, ankles and one half of the shield
change together. Keep skin, hair, pale feathers, bone, gold and the tan half of the shield fixed.

| Monster | Native palette | Colour on changing parts |
|---|---|---|
| 604 Cannibal A | 795 | Charcoal with a mauve cast |
| 605 Head Hunter B | 796 | Olive |
| 606 Witch Doctor C | 797 | Red |


### Review 4 decisions

* Lower the rounded hair mass by 35.46 mm at its lowest point. Blend the lower rows to the neck and spine to
  leave the approved head limits intact. Widen the band from 23 to 32 mm at the front. Plump the lip profiles
  vertically, keep their corners level and smooth the nose wings. Close the shoulder backing at the collar.
  Give the blade knob sixteen segments, more latitude rings and radial normals. See [STOP_B.md](STOP_B.md).
* Preserve the exported topology, weights, sockets, animation and bind matrices. Keep the seven frozen inputs
  listed in work/frozen/manifest.json. Blade and shield share a gear atlas. Keep coincident hide layers separate
  during packing. Use the existing Codex head painting from mm6_natf_codex/references_hd/head_design.png.
  Register the facial landmarks to the new mesh, using the painted curl field inside the rear silhouette on
  three axes. The native outline and the new hair length win over the wider master. Add lid, brow and lip detail
  in surface coordinates. The installed man's skin medians are 112/63/36 on body and 113/64/37 on head. Both match.
* The sculpt supplies contact shading and relief. paint.py works in each material's coordinates, including
  the grain along the tusk and individual feather barbs. Only the collar carries metal. tiers.py uses table
  palette IDs and changed sprite pixels. All variants share the same textures on each level.
* Keep the limbs continuous through the first three reductions. The farther levels bake individual vanes
  onto simplified backing, align the two sides of the cloth and transfer the colour mask separately at rims.
  Preserve the thin forearm, blade point and panel at the higher end of the body budgets.

### Review 3 decisions

* Measure the face against the native front in palette 796. The spans at the cheek, jaw and chin are
  approximately 25, 21 and 8 pixels. The two meshes share anatomy.lift_chin, the mouth surface and the
  continuous transition to the cheeks. Avoid adding a separate crease or any rim at the mouth.
  face_section.py measures both profiles in bind space and appends the overlay to 18.
* The hair turns in toward the jaw and has one continuous arc at the nape. The shoulder feathers
  roll over the upper arm from the collar. Keep the approved head turn. The detailed curls and quill grain
  are unchanged. The plain breast piece is one shell with a short central valley and one perimeter rim.
* The two hip rows start on the belt and dip into the native V in front. Their underlayer has relief of
  its own. The rear tips move inward by about 40 mm. Anchor the roots and blend the left tips toward the
  thigh. The backing fold ends higher on that side to clear the panel. The long front points use the
  existing upper pleat weights. roots.py measures all 44 attachments against the lowest cord at every key.
  The 35 outside the front V stay within 3.86 mm of the cord centreline.
  B_Fringe remains in the skeleton and animation for compatibility, with no vane assigned to it.
* The blade ring meets the lower cuff around the full perimeter. palm.py checks the radial overlap at
  360 angles, as well as the hand and the six shield fixtures. Keep the other prop geometry and the guard.

### Retained decisions

* The hanging panel has eleven sections parented to the pelvis. motion.gather projects the moving leg
  surfaces onto the plane of the fall, fits the pleats by distance along the curve and delays the hem.
  During strides and the lunge it smooths the curve twice over time, checking contact again each time.
  In the gaits four passes also smooth adjacent sections around the knee and refit the edges against the leg.
  drape.csv measures each section's nearest vertex to the leg or lining and the angle of the lower part in profile.
  contact.py checks edges in both directions and asserts 5–15 mm closest approach at every gait key. The cloth can hang free where there is no support.
* Both yellow straps and the wooden handle turn into stitched leather tabs on the inner hide. palm.py
  checks those contacts and the blade mount. The left thumb closes in shield space. The right hand keeps
  its approved shape. Since the Claude round the lowered blade is the
  first and last pose of every clip; use frame 0 for the standing pictures.
* The 29 accepted tip samples in scripts/strike.txt constrain the cut in Blender axes, in metres.
  The front right sole carries until the rear left sole takes the load. measure.py compares every key
  to the retained tip path and checks each support foot within 1 mm of the floor. It also samples
  the leg joints and soles at 240 Hz in f21–25. The supporting sole dips 1.4709 mm below ground
  between keys and clears it by at most 0.768 mm. Keep the elbow bisector and three roll joints per arm.
  The width check cuts the exported mesh at seven sections per arm and fails below 80% of bind width.
* The corpse rolls less at the waist, the feet draw less toward the body and the hem slips over the
  lower thigh toward the grounded shield. The final cloth-to-shield clearance is 9.074 mm. She turns diagonally through 0.54 radians
  around the vertical before the shield comes to rest, preserving the leg and prop positions relative
  to the torso. Both props stay attached. Dead holds the last Death pose.

## For the lead's regression case

`mm6_peasant_f4_actor_model_tiers_share_the_native_height` in HeadlessOutdoorDiagnostics summons 604–606 on
6d07.blv, checks valid posed heights, A in 168–186 units and agreement within one unit. Target 177.1 at scale
107.88625268173915 with no offset. The new file measures 177.099989 in parts.txt. Keep PeasantF4 A as B/C reference. Only those three rows use the old props.
Both change files at installation while retaining ForearmBlade and LeafShield sockets. Keep B_R_Hand for Swarm.

## Animation selection

The work/film audition sheets compare two MM9 fighters, a Legends infantryman and the installed woman
on the new rig. Exact source takes stay in work/donor_clips.json. Both wrists are solved, including on the trials.

| Clip | Source | Decision |
|---|---|---|
| Standing, Fidget | Hand keyed | Stand and idle are nearly identical in the bitmap. Glance to her right, hip shift and independent finger flexion. |
| Walk2, Jog, Sprint | Retarget of accepted installed locomotion | Preserves the distinguishing strides. The library running cycles bunch the knees or bounce. Replant at new limb lengths and solve arm counter-swing around the long shield. |
| Walking, Running | Same gait cycles | Preserve both legacy names at 0.8 seconds. |
| Attack (behind the hit rewritten in the Claude round) | Hand keyed to six sprite extremes | Both library swords cut short. Old strike rises across the target. Step, lateral lift and overhead cut keep the 28-frame timing and 0.543 s impact. |
| Cast | Hand keyed | One free open palm for Swarm with the shield retained. Release at 0.43 s. |
| Hit, Death | MM9 clan fighter plus own keys | Backward recoil and fall, unlike the Legends forward collapse. Control feet, arm spread and weapon landings independently. |
| Dead | Death endpoint | Holds the exact final pose. |

## Binding details

Keep mesh Natf, root B_Pelvis, B_Spine for blending, B_Neck and B_Head for look (±25° yaw, ±12° pitch).
The new skeleton has 76 joints against 122 in the installed model. Retain PeasantF4 A/B/C, scale, yaw, skin IDs,
clip names, events, sockets and stride settings. The only changes in the patch are the two prop paths on each
of the three rows.

| Role | Clip | Seconds | Binding |
|---|---|---:|---|
| Stand | Standing | 3 | relaxed guard |
| Walk | Walk2 | .83 | 1.8 m |
| Run | Jog | .66 | 2.85 m |
| Sprint | Sprint | .56 | 4.11 m |
| Melee and ranged | Attack | 28/30 | .543 s, ForearmBlade and LeafShield |
| Cast | Cast | 43/30 | .43 s, hand_right = B_R_Hand |
| Hit | Hit | .70 | right step back, high oblique guard |
| Dying | Death | 1.30 | thrown back |
| Dead | Dead | 1 | turned hips and extended legs |
| Fidget | Fidget | 3 | glance and flex |
| Unbound | Walking, Running | .80 each | resampled duration of Walk2 and Jog |

The sprite contact is frame 3 for all three variants in sprite_attack_timing.yml. The three prior frames take
2 raw units each in sprite_frame_data_common.yml, or 48 game ticks (SpriteTables.cpp). That is .375 s at 128 Hz.
The clip wind-up therefore plays at .543/.375 = 1.448× until the hit and carries through at 1×. I kept the requested
marker and total duration. The final height test passed. See review/stop_b/game_*.png for the private game tour.

## Rebuilding the clay in a fresh reconstruction

For paint changes on the approved model skip to Rebuilding the candidate. Keep the existing clay aligned with
work/frozen. The clay steps below are for starting again from the sources. Use this folder as the working directory. Retain work/base.npz (CC0 MPFB sampling), work/donor_clips.json
(private take selection), scripts/macro.json and scripts/tune.json. The installed model and the installed man
are read from assets_source as reference. No file in the release tree is an output. Run each line separately.

```sh
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
bash "$C/opus_wave/lane_e.sh" server 4 env TMPDIR="$P/work/tmp" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 PYTHONDONTWRITEBYTECODE=1 bash "$P/scripts/prep.sh"
bash "$C/opus_wave/lane_e.sh" server 4 env TMPDIR="$P/work/tmp" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 PYTHONDONTWRITEBYTECODE=1 bash "$P/scripts/finish.sh"
bash "$C/opus_wave/lane_e.sh" server 4 env TMPDIR="$P/work/tmp" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 PYTHONDONTWRITEBYTECODE=1 bash "$P/scripts/boards.sh"
bash "$C/opus_wave/lane_e.sh" server 4 env TMPDIR="$P/work/tmp" OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 "$P/scripts/knob.py"
bash "$C/opus_wave/lane_e.sh" local 6 env TMPDIR="$P/work/tmp" OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 bash "$P/scripts/light.sh"
```

Use the server lane for geometry and tests, local for the game. light.sh uses a private copy under
work/private_game. first_light.py replaces only the private A descriptor by atomic rename and loads
three separate clay files. B supplies the installed olive reference. After inspection remove the private
copy by its absolute path and clear the diagnostics and source captures from work/tmp. Keep the seven corrected
sheets in review/stop_a. The historical 24_first_glance is from A4. Use verify.sh --existing for tests only on an export already generated with move.sh. confirm.sh checks report presence, exit codes and timestamps.

To recreate base.npz if necessary, before prep.sh run

```sh
bash "$C/opus_wave/lane_e.sh" server 4 env TMPDIR="$P/work/tmp" BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions /snap/bin/blender --background --factory-startup -t 6 --python-exit-code 1 --python "$P/scripts/dump_body.py"
```

The tailored cage in body.py moves joints with the surface. prep.sh builds the reduced body and samples the
donor rigs. finish.sh runs shape.sh for clothing, props and weights, followed by verify.sh. The motion work starts
at motion.py. verify.sh exports the animation and runs the copied checks including reimport in Blender.
boards.sh runs sculpt.sh then final.sh. Inspect gates.txt
and the individual measurements. Contact counts in contact.csv use edges in both directions. The original
auditions in work/film show the earlier trial rig. scripts/audition.py records how the donor trials were
staged. Use the close views, timing.txt and widths.txt for the revised wrist, bend and twist poses.

The sculpt.sh step uses detail.py to reconstruct the subdivided body from the original fitted CC0 cage.
The other surfaces retain their named low mesh parts. The three detail_*.npz files in work are rest-space bake
sources, without image data. The file called detail_low.npz is the high counterpart of low.npz. The other
two are in their own socket frames. Use geo.Mesh.load(path) to read them. For the review only, sculpt_views.py
samples the standing transforms from the exported mesh at the closest triangle in each corresponding part.
The transfer keeps each feather separate to avoid borrowing motion from an overlapping vane.
The grip surface check in palm.py also runs here. It can be rerun alone after a change to the fingers.

## Rebuilding the candidate

All writes stay here. Use P and C as above. Run each job through the lane with the arguments shown.
Do not rerun UV generation on the existing frozen inputs. Only in a fresh reconstruction, after the clay steps and inspection,
run unwrap.sh Head Body Gear (server 4) and finish_uv.sh (server 16).
The latter confirms the clay checks, freezes and bakes. Do not mix an earlier export with new frozen inputs.

The following sequence starts with the existing freeze and detailed sources. If the three bake_*.npz files
need rebuilding, run paint.sh Head Body Gear first on server 16. repaint.sh uses the existing bakes. The two far tools use local
project copies of the scripts and the already available interpreters. Run from this directory.

```bash
natf_lane() {
    local machine="$1" cap="$2"
    shift 2
    bash "$C/opus_wave/lane_e.sh" "$machine" "$cap" env TMPDIR="$P/work/tmp" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1 "$@"
}
S="$P/scripts"
natf_lane server 16 bash "$S/repaint.sh" Head Body Gear
natf_lane server 4 bash "$S/far.sh"
natf_lane server 4 python3 "$S/far_check.py"
natf_lane server 16 python3 "$S/lods.py"
natf_lane server 4 bash "$S/receipt.sh"
natf_lane server 4 bash "$S/final_gates.sh"
natf_lane server 4 bash "$S/physical.sh"
natf_lane server 4 bash "$S/proof.sh"
natf_lane server 4 python3 "$S/difference.py" > "$P/review/stop_b/switch.txt"
natf_lane local 6 bash "$S/game.sh" old old2 old3 height new day dark fall_day fall_dark shade dusk new2 new3
natf_lane server 4 python3 "$S/gallery.py"
```

For a body and head paint change alone, transfer.sh Head Body in the server 16 lane repaints both sets,
projects to the existing body reductions, checks the geometry hash, runs receipt.sh and rebuilds the studio
sheets. Use final_gates.sh and repeat the private tour with gallery.py. Check the timestamps and open the
pictures. Keep game.sh's atomic file replacement. work/private_game contains hard links to release files.
Use only that exact absolute directory for cleanup after the game exits. Keep the work/film audition sources.

Check all four hashes in ready/sha256.txt with sha256sum --check from ready/. No model installation, C++ build or shared tool changes. Meshy spend is zero.
