# mm8_m424: dark elf man (townsman), new model

State (2026-12-23, 08:04): **installed**, waiting for the user's verdict. Old and new side by side: `review/installed_old_new.png`. Back to the old one: `scripts/restore.sh` (backup in `work/before_install/`, this PC only).
Contract: `../opus_wave/BRIEF.md`; ids and history: `../astra_prompts/mm8/A03_mm8_m424.md`; the old model: `../mm8_m424_claude/`.
The pipeline is the pirate's (`../mm8_m412_opus/`), rewritten where this man differs.

## Decisions

- Body: MakeHuman (MPFB2), `scripts/shape.json`; 1.77 m, slim, narrow face, long swept-back ears, both hands with whole fingers and finger joints.
- Look: masters in `references_hd/` and `references_head/`, checked against the native sprites (`review/inputs/native_*.png`). From the sprite and not in
  the masters: laced boot backs, the pocket on his right thigh, the belt's points in front.
- Clothes: shirt, vest and breeches are cut from the body and simulated (`cloth.py`), so folds come from gravity and seams; boots, belt, skirt, shoulder
  caps, cuffs, lapels and collar are lofts (`parts.py`, `trim.py`).
- Hair (`hair.py`, after `trim.py`): seven broad strands swept back from the forehead, one surface function for the detailed mesh and the game mesh (which is
  built from rows and columns, never thinned). Every strand ends in two blunt tongues of unequal length (`FT`, `FE`). Three bone chains at the back, two at the sides.
- Tones: skin a deep red-brown, hair a cool silver grey, after his own sprite; the woman is a little lighter and warmer.
- Paint: nine sets of four views painted by Codex over the bake (`references_repaint/`), projected on frozen UVs; body 2K with a region mask (vest dye only: lapels, band and cap stripes stay white),
  head 1K without tiers. All tones in `scripts/tune.json`: skin target (148, 80, 63), warm red-brown from the native palette.
- Dagger: a new one for both dark elves, see below.

## The dagger (for `mm8_m424` and `mm8_m428`)

File: `/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m424_opus/export/mm8_m424_dagger_opus.glb` (from `scripts/dagger.py`; picture `review/st2_dagger.png`,
old one at the right). The installed `mm8_m424_dagger.glb` is not touched. Same `Dagger` node frame as the installed file, so it binds in the same place:

- origin in the middle of the grip; **+y up the blade**, **x across the blade: both edges lie at +x and -x**, z out of the flat. Metres, no node transform.
- grip y -0.052 to 0.050, half width .0112 to .0132 in x, .87 of that in z (the fist channel is .0135); guard y .045 to .072, its knobs at x = +-.054, reach .059
  (installed: +-.045); pommel down to y -.0725 (installed -.067).
- blade y .052 to **tip .375** (installed tip .325: 5 cm longer, as in the sprite), half width .015, thickness .0084 with a ridge. Checks that use the tip need the new value.
- 286 / 154 / 50 / 50 triangles (LOD0 to 3), closed parts wound outwards, single-sided, variants `m424_a`, `m424_b`, `m424_c`, one 512 texture set.

## Donors (auditioned with `audition.py` as stick figures; pictures in `review/aud_*.png`)

| Clip | Donor | Why |
|---|---|---|
| Standing | mm9/NOBLEMAN `stand` | a relaxed townsman, arms at the sides; breathing added. A first version held the dagger up and out: the user rejected it (`rest.py`) |
| Walking, Running | mm9/NOBLEMAN `walk`, `run` | same man; a real run with flight |
| Attack | mm9/HIGHWAYMAN, the level cut | the sprite's attack: the dagger hand drawn back out to his right with the left arm forward, then a level cut across to his left; a step in with the left foot is added |
| Hit | mm9/NOBLEMAN | thrown back from the hips, feet stay, arms fly up, as frame N of the sprite |
| Fidget | own arm, hand and dagger path on the nobleman's stand | the sprite's dagger toss: no donor has one |
| Death, Dead | lomm/NOBLEMAN | falls on his back with the legs in the air, as the sprite |

Rejected: one cut each of lomm/BANDIT and mm9/CLANSOLDIER (diagonal cuts from above, fine arcs but not his attack), another of the BANDIT (winds up
over the shoulder), two more of the HIGHWAYMAN (overhead chop, backhand). The donors' own clip names stay out of git: `work/donor_clips.json`, read by `donor.py` and `clips.py`. The donors' wrists are never used: the hand follows the forearm
and a chosen blade direction (`wield` in `clips.py`).

## State (measured 2026-12-23 on `export/mm8_m424.glb`, the installed file, sha256 fab03726...; meshes, LODs and textures are those of 39674f72...)

- Triangles 11,961 / 6,351 / 2,922 (624 lining) / 1,794 (408 lining), without the dagger (286); limits of the lead 12,000 / - / 3,000 / 1,800. 69 joints, at most 4 influences. LOD0 is the one accepted at STOP A, the clips are those of 2026-12-23 10:28 (relaxed stand, steadier head in both gaits) (`verify_glb.py`: 0.0 mm).
- `check_glb.py` no FAIL; `gait_gate.py` PASSED (1.516 / 2.6896 / 110.9); `see_through.py`: 57 / 1,403 / 2,538 / 5,185 holes at LOD0 to 3, of 4.05 M rays each (LOD3 .13 %, mostly behind the open chest and in the sleeve ends).
- Outline and colour error against LOD0's neighbour level (audit, at the switch distance): 1.6 / 5.5, 4.6 / 10.1, 5.3 / 8.2 %. All worlds validate: 1,382 descriptors, 0 refused.
- `hand_gate.py` (STOP A geometry, unchanged): clean but for 1 frame of Death (13) with 3 hair triangles, accepted. Grip: skin at most 1.5 mm inside. Blow .667 s, native .625 s (1.07); edge 0 to 4 degrees off its path.
- Skin (`skin.py`): face median (146, 80, 64), sd 21.5, fine detail 154 % of the painting; hands (142, 76, 60). Atlas body 67.3 %, head 70.1 %, stretch p90 1.18 / 1.19; density spread 2.5 (hidden parts and linings are small on purpose).
- Weak texels (`weak.py`, no painted view sees them well): head 9.5 %, body 14.8 % of what light reaches: soles, inner thighs, undersides of the sleeves, crown. Picture `review/B_weak.png`.
- Longest stretched edges: shirt armpit 3.8 (Death), crotch 3.0 (Running), neck skin 2.9 (Death), accepted.

## Lessons
- Stand: do not raise the weapon arm of a townsman to show the weapon. A default pose is seen all the time; the donor's relaxed stand is the measure (hands about 30 cm from the middle, 3 cm above the pelvis joint).
- A blade in a closed fist stays 45 to 60 degrees off the forearm, so the height of the hand decides how far it can point down: hand 3 cm above the pelvis gives 7 degrees below level, at pelvis height 14.
- A new rest pose does not need new clips: lay the difference between the two stands on the arms, faded out before the action (`rest.py`). Hair, skirt, feet and blow stay bit for bit. Lead the wrist along a path and push it off the body; blending joint angles drags the hand through the skirt.
- Head swing in a run: here the hips moved 1 cm and the chest tipped 8 degrees. Lean spine, chest and neck back until the head follows a third of its old path, keep the arms' own directions (`calm.py`).

- Face: thinning a sculpted head breaks lids and lips first. `face_low.py` starts from the sculpted base cage (4,636 points, symmetric), welds both lips on one drawn line, locks the loops
  of lids, lips and nostrils and collapses half the face, mirrored. The clay pictures hide small pockets: `look_check.py` (one real light) showed a dark one under the corners of the mouth.
- A light shard in a nostril was the far side of the wing, seen under an edge that stood too high: lower the edge, a darker colour does not help.
- Blade seen from the front: turn the **forearm about the blade's own direction** (`SHOW`), so the wrist stays straight and the blade's direction, the carry and the start and end match stay as they were.
- Grip: move the dagger in the hand first, then the fingers (`grip_fit.py`); closing the fingers alone cannot reach a handle that stands off the palm. For a toss the fingers open only after the
  handle has left them, or they pass through it.
- Hair on a turning head: three chains simulated one by one tear apart in a fast turn (up to 75 degrees between them), and a step by step lift cannot repair that. `hair_fit.py` starts from
  the hair's own set carried by the head with a small lag and solves all nine joints of all frames together (contact 4.5 mm off vest, lapels, collar and caps; ties along the chain, across the
  chains and over time), first as one sheet, then per chain. About 100 s for 43 frames. Weak ties crumple the strands; ties of .8 gave 50 degrees and 11 a frame at most. Used for Attack only; Death keeps its accepted hair (`death_hair.npz`).

- Eyes: a ray through the open lids ends at the back of the socket. Seat the ball on the lids (`head.py`), and look at the far eye from three-quarter.
- A closed fist: nearest-skin weights mix fingers that touch, and the hand tears when it opens. The hand keeps the body's own weights through subdivision and
  thinning (`head.py`, `rig_mesh.py`). Film the open hand.
- Run: the donor's stride (3.85 m/s) would play at two thirds speed for the game's chase; `stride=.76` in `clips.py`. Ask `gait_gate.py` for the speeds first.
- `CARRY` (blade direction at rest) decides the wrist in all clips: nearly level keeps it at 23 degrees; dipping 16 degrees cost 33.

- Lining vertices take their weights from the nearest cloth vertex (`rig_mesh.py`), not by index: a shifted index stretched the caps eightfold.
- Grip: a circle through the finger bones says nothing about the skin. `body.py` opens each finger until its skin leaves room for the grip; `extra_gate.py`
  measures hand against grip and the longest stretched edges in all clips (`hand_gate.py` leaves that pair out).
- Small creases (the frown) become dents when the head is thinned: smooth them in the game mesh, the bake carries them; thin the head with symmetry on.
- Between the legs the weights go by position (`rig_mesh.py`), and the cloth's pucker there is smoothed (`high.py`), or the crotch tears open in the run.
- The lapels sit 3 to 5 mm proud of the thinned vest, whose long edges came through at the shoulder.

Far LODs (2026-12-23):

- `preserveboundary=True` in MeshLab's collapse **locks** border edges. The shirt has a jagged cut under the vest (248 border edges): LOD3 kept exactly those 248 triangles and lost
  both sleeves. Borders get a weight only (`boundaryweight`). `build_far.py` now stops when a part keeps less than 60 % of its surface or 75 % of its extent.
- The part of a far triangle comes from its corners (`farparts.far()`: they are LOD0 vertices), never from the nearest LOD0 triangle centre: that was wrong for 8 % of LOD2, 13 % of LOD3.
- Parts that lie on others (band, belt, lapels, collar, caps, cuffs) are lifted 3 to 9 mm at LOD2 and LOD3 (`line.py`, `LIFT`), or the coarser cloth below comes through.
- Dark, hidden LOD0 surfaces and the cut edges of lapels, band and collar are left out of the texture transfer, and each far texel searches its own part only (`Tree` in `transfer_far.py`): the shared
  search takes the nearest triangles of any garment first, and 6 % of the texels got another garment's paint.
- Skin under the shirt and shirt under the vest go before the reduction (`UNDER`, `build_far.py`): at LOD3 they only came through. Not above 1.41 m, or the vest's lining shows in the open collar.
- LOD2 and LOD3 need normals of their own shape before the normal bake (`smooth()`); LOD0's sit in folds that are gone, and the normal map turned blotchy.
- **LOD1, too:** the shared builder welds a cloth, its cut edge and its lining at the hem into one sheet. At LOD1 the lining's UVs and averaged normals slid outside: dark hems, caps and boot cuffs, 1,243 of 3,225
  body normals more than 30 degrees off. `build_lod1.py` joins only vertices that face the same way,
  `lod1_normals.py --normals` takes LOD0's normals at the same UV,
  `stitch_lod1.py` puts the borders of the separate sheets back on common points, `lod1_normals.py --lift` raises band, lapels and belt a little above the coarser cloth.
  Four traps in the stitch, each seen only in an enlarged game picture and in no number: the visible cloth must keep its place (edge and lining come to it), normals must be taken before the points move,
  only sheets that share a line at LOD0 may be joined (lapel and vest only lie close), and the reduction itself leaves tiny holes. Belt, skirt band, lapels and collar are not reduced at LOD1
  (`protected_points`): the collapse pulled corners of their fronts onto the cut edge.
- Hairline: the hair's open edge is tucked under the skin and the line one sees lies about 5 mm **above** it. Rim tone as bright as the skin beside it, no crease in the normal map there, vertex normals taken
  from the skin (`rim_normals` in `export.py`). The skin is tinted by the signed distance: fully above the open edge, ending just below, with short single hairs over the end (`hairline()` in `compose.py`,
  `foot`, `short` in `tune.json`). Tinted alike on both sides it was a pale band, with regular streaks a comb.
- Brow, socket and lid ran together into a black bar at play distance though the face was right close up: `faceshade()` in `compose.py` lifts socket (.42), brow (.18) and the core of the cheek hollow (.34). Judge it at the
  distance of the normal game shot.
- Belt and lapels are not collapsed at LOD2 and LOD3: every collapse scalloped their edges. The triangles come from trousers, shirt, hair, and from lining below the chest that only faces other cloth (`line.py`).
- LOD3 has no pocket; its shade is baked into the trousers, so that cloth is left out of the texture transfer (`transfer_far.py`).
- The score printed by `repair.py` is taken before the twins; the one that counts is `audit_final` in `lods.sh`. And a good score is no proof: look at each level enlarged in the game.
- A mask that cuts a picture out leaves an edge where the filler begins (temple): keep the fine grain, replace only the broad tone (`project.py`).

## Commands

- `bash scripts/any.sh <command>`: second machine first, else a heavy slot here. `bash scripts/steps.sh "a.py args" "b.py | c.py"`: steps in order, `|` side by side.

- **Paint to game:** `bash scripts/build.sh merge|compose` -> `bash scripts/lods.sh [far]` -> `bash scripts/candidate.sh` -> `python3 -B scripts/ingame.py $PWD <run> --world mm8 --ids 19,20,21 --cand`
  (`--lod n`, `--look`, `--face 90`, `--turn 180,150,-120`, `--clip Attack`: peasants flee, so the attack is only seen this way). Pictures: `scripts/stop_b.sh`, in the game `scripts/stop_b_game.sh <run>`. Gates on the final file: `scripts/final_gates.sh`, `scripts/skin.py`, `scripts/weak.py`.
- Shape again (would break the frozen UVs): `any.sh bash steps.sh body.py suit.py "cloth.py shirt | cloth.py vest | cloth.py trousers" "head.py | parts.py | trim.py" hair.py high.py low.py rig_mesh.py`
  (hair needs trim's collar), then `any.sh env W=200 bash scripts/round_a.sh`: clips, strips, gates, untextured GLB, `check_glb.py`, `see_through.py`, `look_check.py`, gait gate, pictures.
- Donors: `../claude_shared/gltf_venv/bin/python scripts/donor.py`, before `clips.py`.
- Install: `scripts/backup.py` (once), `scripts/install.sh`, `scripts/validate.sh`, `scripts/inst_shots.sh old|new`, `scripts/installed_sheet.py`, `../opus_wave/cooked_check.py` before and after the pictures; back: `scripts/restore.sh`.

## For the lead: regression case

`mm8_dark_elf_peasant_actor_models_keep_native_roles`. Node `M424`, materials `M424` and `M424Head`, tiers `m424_a/b/c`. Clips: Standing 3.0, Walking 1.2 (was `Walk2`; `stride_length` 1.5160), Running .867
(`run_stride_length` 2.6896), Attack 1.4 (was `Walking`; blow .667 s, native 5 ticks = .625 s, ratio 1.07), Hit 1.067, Fidget 2.1, Death 1.3, Dead 1.0 s.
Standing height 1.76 m, so `scale` 110.9 for the same 196 units. The `Dagger` joint also moves (toss), not only turns.

## Reduced levels (installed 2026-12-23, lead's order)

- Triangles now: colour 11,961 / 5,522 / 2,021 / 1,053, shadow 1,608 / 1,608 / 854 / 503; dagger 286 / 87 / 50 / 50. LOD0, clips, skeleton and LOD0 textures are byte-identical to the file before.
- **`scripts/lods.sh` and `scripts/dagger.py` still build the heavier meshes (6,351 / 2,922 / 1,794, dagger 154 at LOD1).** After any rebuild of the model run the reduction again:
  copy the new export to `work/reduce/before/source_mm8_m424.glb`, then `scripts/reduce/final.sh` (all steps, writes `work/reduce/cand/final/`, installs nothing). Settings: `scripts/reduce/cfg/`. Installing: `scripts/reduce/install_reduced.sh mm8_m424 mm8 <names>`.
- What it does: smaller budgets per garment in `build_far.py`, then every vertex is fitted back onto LOD0's surface (`scripts/reduce/fit.py`, called by `red_line.py`), so limbs keep their width; LOD1: only the head is lighter (ratio .33); the shadow levels 0 and 1 are LOD2's outer cloth.
- Proof: `scripts/reduce/film.py` and `cmp.py` (old and new in the game, same frozen frames); sheets in `work/reduce/sheets/`. With the project's own settings the same scripts give the old file byte for byte.
- See-through with the present clips, old and new: LOD1 1,438 / 1,427, LOD2 2,543 / 2,334, LOD3 5,126 / 4,690 (the counts higher up are of older clips).
- What stopped it: LOD0 has only 2.6 % to give; body at LOD1: sleeves and caps change; LOD2 below 2,000: step to LOD1 over 10 %; LOD3 without the lining of the caps: holes at the shoulders.
- Backup of what was replaced: `work/reduce/before_install/` (sources, cooked files with textures, exports, `sha256.json`). `actors.yml` was not touched.
- **Second install the same day (18:22):** LOD1's head made again with the texture-aware collapse (no texel of another part on the face), shadow doubles joined. Now installed: `work/reduce/cand/final/mm8_m424.glb` (sha256 fab1f04f..., LOD1 5,521). `scripts/reduce/final.sh` makes it. Backup of the first reduced install: `work/reduce/before_install2/`; of the heavier model: `work/reduce/before_install/`. Films and trial candidates are deleted; the sheets are kept.
