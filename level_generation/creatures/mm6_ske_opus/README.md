# mm6_ske_opus: the MM6 skeleton with the cutlass, hand-built

**INSTALLED 28 December 2026 on the user's word** (`opus_wave/install_leadg.sh`), with the old clip names kept as second names for published mods. Way back: `work/before_install/`. Every "not installed" below is older.

Batch of lead G. Task: `../opus_wave/lead_messages/mm6_ske.md`. Nothing is installed from here; the installed model is
`assets_source/worlds/mm6/models/mm6_ske.glb` and its sword is shared with another world's skeletons (never change it).

| Step | State |
|---|---|
| STOP 0: study, limb table, donor auditions, cutlass in grey, plan | accepted 2026-12-26 |
| STOP 0b: every clip finished on the stick skeleton, cutlass guard, stand | done 2026-12-26 (`review/stop0b/`) |
| Body, rig, clips (STOP A) | accepted 2026-12-27 with changes, head shape too (`review/stopA/`) |
| Paint, three tiers, candidate (STOP B) | done 2026-12-27 (`review/stopB/`) |
| Review panel, two rounds and their repairs | done 2026-12-28 (`review/panel1/`, `review/panel2/`: never write there) |
| Panel round 3, four small repairs | done 2026-12-28 (`review/panel3/`: never write there) |
| New head from the installed skull, dark paint of all holes, far levels again | done 2026-12-28 (`review/dark/`, `review/reduce/`, "The head", "Far levels") |
| Installation | the lead's: `ready/INSTALL.md` |

## Recognisable from 10 m

1. Tall and long-legged: the hip joint sits at 54 % of the height, thigh and shin 27 % each, small upright skull (12 %).
2. Very wide stand, feet 30 % of the height apart and turned out, thighs slanting outward, shins nearly upright.
3. High, round, smooth dome over a small face.
4. Calm wide-open grin: one dark curved gap from cheek to cheek, no clenched teeth, no angry brow.
5. Round glowing red eyeballs that fill the sockets (dull dark red in tier C).
6. Long bare neck leaning forward, jaw branch standing clear of the neck.
7. See-through chest: about ten thin ribs a side with air between, straight breastbone, big shoulder blades like wings.
8. Open waist: a bare column of 4 % of the height between the rib arch and two wide pelvis wings.
9. Two separate bones in forearm and shin with a clear gap, knobbly knees with a round kneecap set outward.
10. Right arm low and away with a broad curved cutlass (coppery brown, light along the back), free arm out with an open
    hand in front of the waist: cocky, never hunched. No cloth, no sinews.

Tiers: A ivory, B yellow, C dark red over the whole bone. The cutlass changes a little too: A copper, B golden bronze,
C pale with reddish patches.

## Limb table (`scripts/measure.py`, raw bitmaps, stand = 273 px = 1.546 m)

| Part | % of height | m | Installed % |
|---|---|---|---|
| Upper arm / forearm / hand | 14.9 / 17.7 / 9.0 | .231 / .274 / .139 | 17.9 / 17.6 / - |
| Thigh / shin / foot | 26.6 / 28.3 / 15.4 | .411 / .437 / .238 | 25.3 / 25.6 / - |
| Shaft: upper arm / each forearm bone | 1.1 / .9 | .017 / .014 | |
| Shaft: thigh / shin / outer shin bone | 1.7 / 1.7 / .4 | .027 / .026 / .006 | |
| Skull wide / deep / high with jaw | 8.1 / 10.3 / 11.7 | .125 / .159 / .181 | |
| Shoulder joints apart / rib cage wide, high, deep | 18.7 / 14.7, 16.1, 12.1 | .289 / .227, .249, .187 | 14.7 / - |
| Pelvis wide, high, deep / hip joints apart | 15.8, 12.1, 7.3 / 9.2 | .244, .187, .113 / .142 | - / 13.4 |
| Heights: chin, collar bones, rib arch, pelvis top, hip, knee, ankle | 88, 84, 67, 63, 54, 29, 4 | | |

A pixel is 5.7 mm, so shafts are good to about half a pixel (3 mm: a fifth of a forearm bone, half of the outer shin
bone); lengths to about 2 px. The front and the side view disagree about the cutlass hand by about 25 px (it hangs low in
the front view, at the hip in the side view); the stand follows the side view, so the right wrist is 6 % of the height too high from the front. The body uses .243 / .262 / .411 / .425
for upper arm, forearm, thigh, shin (mean of the views where the longest one is a single reading).

## Clips on the stick skeleton (donor names only in `work/*.json`)

| Clip | Length, stride | Made from |
|---|---|---|
| Attack | 1.43 s, hit .60 s (1.2 times slower than the engine's .50 s, wanted) | one performer's wind-up and blow for the arms and chest; own hips, weight, step and head |
| Death / Dead | 1.6 s, at rest from 1.25 s / its last frame | keyed after the six native frames, feet planted |
| Hit | .77 s | keyed after the six native frames, feet planted |
| Fidget | 2.4 s | a performer's trunk and arms on his own legs: lifts the cutlass and looks at it |
| Standing | 3.0 s loop | own stand from the sprite, slow sway |
| Walking / Running / Sprint | 1.07 s, 1.52 m / .70 s, 2.75 m / .57 s, 3.45 m | performers' trunk and arms, feet laid out anew: heel, flat sole, ball |

`actors.yml` needs the new strides at installation (now 1.5398 / 2.5469 / 3.6026), and its walking and running entries name
the clips `Walk2`, `Jog` and `Sprint`: keep those names in the file or change the entries.

Attack in numbers: hand 6.1 body heights a second, point fastest at the hit (18.3 m/s), edge 17 degrees off its path there;
point 1.22 m ahead and 1.05 m high at the hit; pelvis turns 22 degrees back and 21 through, chest 44 back and 34 through;
left foot steps 20 cm with 8.5 cm lift. Peaks in turn: hips, chest, arm, forearm.

## Body (STOP A)

Every bone is sculpted as a solid form (`scripts/skull.py`, `trunk.py`, `limbs.py`), 2.9 million triangles for baking; the game mesh
is laid on it: rings or bars for long bones, sheets for the blades, thinned skins for skull, thigh, upper arm and wrist. 11,995
triangles: skull 2,268, ribs and breastbone 1,912, vertebrae 1,363, hands 1,408, feet 1,284, legs 1,244, pelvis 948, arms 852,
shoulders 716. Measured against the sprite (`work/limbtable.txt`): shafts within 7 %, lengths within 5 %, hand +9 %, pelvis
depth +10 %, rib cage height +9 %; the outer shin bone is 8 mm where the sprite shows one pixel (6 mm). Heights within 1.4 % but the right elbow
(+1.8) and wrist (+6, see above).

Rig: 61 joints (one for the neck was enough, the low back vertebrae share the installed spine joints). Clips are solved on the
stick skeleton and extended in `scripts/rig.py`: the radius crosses over the ulna with the hand's turn, the kneecap takes half of
the knee's bend, the shoulder blade follows 16 % of the arm's swing. The right hand is closed round the cutlass by
`scripts/gripfit.py` (every finger bone within .1 mm of the handle).

Real mesh in every clip (`work/bodycheck.txt`): no joint opens more than 2.5 mm beyond its rest gap, but the outer end of the right
collar bone, 4.3 mm in the death. Nearest approach: cutlass to thigh 7 mm in the sprint, right arm to ribs 12 mm in the attack, skull
to right arm 3 mm as he falls on it. Lowest bone -6 mm (thumb under the cutlass, corpse).

### Attack, the eight questions of the review panel

1. A slanting downward cut, from above his right shoulder to his left hip; reads at once and fits a broad curved blade.
2. The cutlass goes back over the shoulder, point behind him, elbow bent, chest turned 44 degrees.
3. `4_path.png`: one arc from behind the head through the victim's place; at the hit the point is 1.22 m ahead, 1.05 m high.
   Way up and way down cross behind the head, no stop or corner in the blow.
4. Edge against its path: 11 and 22 degrees two and one frames before the hit, 17 at the hit, 18 and 4 after. The hand turns
   27 to 40 degrees a frame through the blow and up to 54 on the way up (frame 6), above the panel's 30. The wrist is at its
   limit (58 degrees) in the wind-up.
5. The grip is one fixed pose: no sliding, no finger through the handle.
6. Hips, chest, arm, forearm peak in turn; the left foot steps 20 cm, no foot slides; the cutlass runs on for .13 s, then back to the stand.
7. Nothing passes through anything: arm to ribs 12 mm, cutlass to body 36 mm.
8. The free hand is flung forward and out as a balance, open, a fist only when he is hit and in the run.

The spin scan flags two upper-arm turns: 70 degrees in one frame at .43 s (start of the blow) and 72 at 1.03 s of the death
(the arm taking the fall).

### Better than the installed model

1. Joints: heads sit in sockets with dark pads between; the installed collar bones, hips and wrists float apart.
2. Skull: dome, calm open mouth, round eyeballs, a jaw branch clear of the neck; the installed one is a ball with clenched teeth.
3. Chest: ten thin even ribs a side from spine to breastbone, falling to the front; the installed ribs are uneven loops.
4. Shoulder blades exist as wings; the installed model has none. Pelvis with two blades and an open ring instead of a mask.
5. Hands and feet of single bones; a grip that touches the handle; the installed foot is a wedge with toes painted on its end.
6. Broad curved cutlass with a curled guard instead of a narrow sabre.
7. Attack with hips, chest and a step, at the victim's height; walk and runs with planted feet.

### Still wrong

1. Neck: from the side the sprite's is thicker and stands steeper; ours leans more and is thin.
2. The right wrist is 6 % of the height too high seen from the front (the sprite's views disagree).
3. Kneecaps look small and button-like; processes of the vertebrae are plain prisms; wrist and ankle blocks are faceted.
4. The hand turns more than 30 degrees a frame in the blow; two upper-arm spin flags; the cutlass passes 7 mm from him in the sprint.
5. The cutlass stays in the closed hand when he dies.

## Paint (STOP B)

57 Codex paintings, one bone group and one view each, projected onto frozen UVs (`references_repaint/CODEX_BRIEF.md`). Body 2048
(68.1 % used, 1,703 px/m), head 1024 (65.1 %, 2,417 px/m), cutlass 1024 (45.9 %, 2,452 px/m). All grading is in `scripts/tune.json`:

- Bone is never grey: its green and blue have a ceiling against red that falls with brightness (`warm`). Finger and foot joints are lifted
  (`joints.small`), single dark smudges on shafts too (`joints.smudge`), and the chin's long grain is softened (`jaw_calm`).
- Tiers: region mask (R whole bone, G old stain) and ramps from palettes 816 to 818; the cutlass has its own ramp.
- The Lord's light lines (`ridge.py`, `ridge` in `tune.json`): mask channel B holds a narrow line along upper arm, ulna and radius on the side that faces the player, knuckles, a few tooth faces,
  guard, bevel and edge. Only skin C has a third ramp; the engine ignores a channel without a ramp, so A, B and the shared base colour are the same to the bit. Line width counts at 5 m: under 5 mm it is gone.
- Views: the best picture counts nearly alone. On the skull the front picture has priority over top and under (`PREFER` in `project.py`): "under"
  was mixed in just below the brows and drew a straight line across the forehead.
- Eyes: nearly black base colour, the light comes from the glow map, so the factor per tier works (C one half). The red core is half as wide as
  the socket (`eye.size`); a smaller one is gone from 3 m on. Sockets black up to the edge.
- Tier C: `bright` is linear light (+25 % on the screen is about x1.65); `soft` below 1 lifts the shadows; `tone_from` keeps them brown.
- Cutlass: metal .2, rough .5, specular mask .16: more of it lays a white sheen over the blade and it reads as steel. The sprite shows a matt copper with one broad shine; at metal .55 it mirrored the sky and looked like steel.
- Shade: the rest pose's contact shade would stay as dark discs on ball joints; `bake.py Body alone` bakes every bone by itself instead.

Order: `g.sh project.py <sets>`, `g.sh merge.py Body -- merge.py Head`, `g.sh compose.py -- tiermap.py`, `python3 scripts/export_paint.py`,
`LOCAL=1 scripts/candidate.sh`, `scripts/private_game.sh`, `scripts/game_set.sh <run>` (empty name = final folders) (delete `work/private_game` afterwards), `scripts/ready.sh`.
`export.py`, `stopa.sh` and `all_stopa.sh` write the **grey** body over `work/tools/export` and `work/film`: run `export_paint.py` after them.
`scripts/tv.sh` renders the painted model from any side, `scripts/far.sh` the rough far-level preview.

Attack, sword arm: the blade's path does not depend on the elbow. `keep` and `swing` in `work/attack.json` say how evenly the elbow swings about the
line shoulder to hand (keep 1 = as in the take: the forearm rolled 43 degrees in one frame; now .3: 18, 23, 23, 12); `roll` then sets the edge.

What the first review panel looks for is measured by `scripts/panel.py` (-> `work/panel.txt`): cutlass roll about itself per frame (at most 15), how
much of it the victim sees, turn of the arms, swing foot, first and last frames against the stand, resting heights in Death, fingers on the grip.
`moves.settle()` makes Attack, Hit and Death begin (and end) in exactly the stand. `EYE=1 scripts/tv.sh` films from the victim's eyes.

What the panel's first round found is measured by `scripts/panel2.sh [clips]` (-> `work/panel2.txt`, 10 s): `fields.py` (partuv_venv, again after every change of vertices)
stores a distance field per rigid bone group, `bones.py` poses them, `panel2.py` lists every bone group that goes through another in any frame, the sideways bend of the sword
wrist, the gap of radius and ulna, the blade's turn and the heel's rise per frame, finger bones against the hilt. `quick.py` draws any pose in seconds without Blender.

- Grip: the hilt lies 23 degrees across the palm (`seat.json`, `gripfit.py 23` fits fingers and thumb to the facets -> `grip.json`). Solver landmarks `fdR`/`blR` are edge and blade of the cutlass, not of the hand.
- Form after round 1: `shape2.py` moves vertices of the frozen body (bowed radius and ulna, broader neck and low back vertebrae, fibula further back); UVs, triangles, weights and maps stay. Start: `work/frozen_base/` (must stay). Neck bodies are 3.3 to 3.9 mm wider to each side in front only (`SIDE`), the shoulder blade bulges 2.3 mm off the ribs.
  `exact.py` measures hand to hilt and blade to ribs on true triangles (the distance fields are too coarse below .5 mm); `exact.py push` writes `finger_push.npz`, the way of the right hand's finger vertices out of the hilt.
- Shoulder blades: `glide.py` turns them per frame by the smallest angle that keeps them 3 mm outside the ribs.
- Attack: arm, chest and blade run on their own clock (`attack_time.py` -> `warp` in `work/attack.json`), equal at the hit.
- Feet: `footline.py` gives every foot a full attitude: the heel rises about the line of the toe joints (25 degrees oblique), not about the ankle's side axis, so nothing flips when ankle to ball passes the vertical and no toe leaves its joint.
  `feet.py` is the gate (turn per frame, heel in the shin on keys and half keys, toe gaps, big toe inward); `gates.sh` runs it and `leadg_flips.py`. `panel2.py` treats neighbouring joints as joints and therefore did not see the heel in the shin.
- `blow.py`: per frame of Attack the travel of hand, point and free hand, turn of the blade, edge, share of the picture the blade fills for the victim. `rest.py`: the corpse's free hand over the floor.
- Gaits: one curve for the foot's pitch over the whole step; `gait_fit.py <clip> <mm>` searches roll-off, lift and swing with heel height, toe clearance and drag held.
  `HIGH=1` keeps the full heel height: that way the sprint went from 94 to 77 mm of heel rise per frame without a lower heel.
- `views.sh` draws the painted sheets 9 to 13 of `review/stopB/` (attack from the victim's eyes and the sword side, corpse, fall, sprint). Variables for a heavy job belong into the command (`env EYE=1 ...`, see `tv.sh`): the bench server does not get the caller's, and a sheet then looks plausible but is another view.
- Fall: the right foot skids forward (`FR` in `death.py`), so that leg stays in front of the cage; `fall_try.py` = bench.

## Plan

Joints as planned (built: 61, see above): all 54 installed names stay (`Jaw` and `Sword` included); added: a radius joint per forearm (the bone runs from the
elbow's outer side to the wrist's thumb side and crosses over when the hand turns), a kneecap and a shoulder blade per
side, one more for the neck and one for the low back: 62. Every bone rides on one joint; neck and low back vertebrae move whole (one
weight per vertebra, shared by two joints at most); the rib cage is one rigid piece. Dark cartilage pads inside hips,
shoulders, elbows, knees and between vertebrae, so no gap shows in any clip.

The planned triangle table is superseded by "Far levels".

## Far levels

| | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---|---|---|---|
| Body | 12,000 | 3,712 | 1,406 | 767 |
| Shadow mesh | 1,240 | 1,050 | 552 | 338 |
| Cutlass | 1,189 | 589 | 290 | 140 |
| Own texture, body / cutlass | | 1024 / 512 | 512 / 256 | 256 / 128 |
| Largest size on the screen (corpse) | | 550 px (825) | 220 (330) | 88 (132) |
| Ribs a side, sections each | 10 | 10, 8 | 10, 4 | 7 |
| What stopped it (`review/far/5_limit_*.png`) | | six sections a rib: a kink in the front ribs; 2,940: hips cut, brow and neck change | 1,095: six thinner ribs are seen | 589: ribs become stripes, feet come loose |

- `scripts/far.json` says per level which bones become what: `slim` (thinned, then moved back to LOD0's width, depth, height and length), `bar` (a three- or four-sided bar through chosen sections of the bone), `ribs`,
  `vertebrae`, `cutlass`. `1b 2b 3b` are the refused lower steps. Bars are open at hidden ends (the far materials are double-sided, the engine honours it).
- Rebuild: `scripts/far_all.sh` (all, 8 to 12 minutes) or `scripts/far.sh <levels>`, then `export_paint.py` and **after it** `export_far.py` (it refuses a file that has levels already), `candidate.sh`, `ready.sh`.
  Every change of LOD0's form or paint needs all of it again. `far_parts.py gain` measures the light of every body part against LOD0 and writes `far_gain.json`, which the next bake uses.
- Checks: `far_cmp.py <level> all` (every frame of every clip, four sides, against LOD0 and the level above), `far_joints.py 1 2 3` (openings at the joints and the floor, every frame), `far_flicker.py` (thin bones without
  anti-aliasing), `far_shadow.py` (shadow meshes against LOD0), `far_game.sh` + `far_game2.sh` (game; need `private_game.sh` and `far_pose.py attack=Attack:14 running=Running:5 corpse=Dead:0`), `far_sheet.py`, `far_tomb.py`, `far_strip.py`.
  `ingame.py --corpse` does not show the corpse any more (the three stand): use the frozen pose.
- Only the pictures anew, shapes and charts kept: `far_paint.sh` (`NOSWORD=1` leaves the cutlass out, 7 minutes). `HOLE` in `far_bake.py` darkens the depth of the holes on LOD1 and LOD2; `far_holes.py` measures them at every switch.
- Result over all frames (356 frames, 4 sides, final paint): cover against LOD0 .99-1.01 / .95-1.02 / .93-1.04, overlap with the level above at least .93 / .86 / .82, light against LOD0 .97-1.06 / .95-1.07 / .95-1.19.
- Identity with the state before (`work/before_reduce/`): `opus_wave/same_but_lods.py`; result with the other file checks in `work/far_files.txt`.

## Commands (repository root, no heavy job but the films)

- `python3 scripts/native_sheet.py`, `scripts/measure.py`: sprite sheets, pixel grids, limb table.
- `python3 scripts/cutlass.py`: writes `export/mm6_ske_sword_opus.glb`; `scripts/shot_cutlass.py` (Blender) the picture.
- `scripts/donor.py <key>`: samples a donor (GLB with `../claude_shared/gltf_venv`, FBX inside Blender).
- `python3 scripts/audition.py <group>`: donors side by side on the stick skeleton (STOP 0).
- `scripts/attack.py`, `death.py`, `idle.py` (hit, fidget, stand), `gaits.py`: the clips; `clips.py` puts all into one file.
  Shared helpers in `moves.py` (wrist limits, even elbow swing), `retarget.py`, `proxy.py`. `attack_draft.py` and `death_draft.py` are
  superseded.
- `bash scripts/sculpt_all.sh [parts]`: sculpts the bones (mesh library venv) -> `work/s_*.npz`, prints the triangle count.
- `python3 scripts/export.py`: body, rig and clips -> `work/body/ske.glb` (installed names), `work/tools/export/ske.glb` (names of the
  shared gates), `work/film/body_All.glb` (with the cutlass).
- `bash scripts/stopa.sh`: stills of `review/stopA/`, gates (`work/gates.txt`), holes (`work/holes.txt`), limb table;
  `bash scripts/films.sh`: clip strips and `work/bodycheck.txt`; `python3 scripts/path.py`: the traced blow.
- `bash scripts/joints.sh low|high`: every joint from close -> `work/tmp/joints_*.png`.

## The head (since 28 December 2026)

The user preferred the installed model's skull, so the head was rebuilt from its source: the 16,000-triangle sculpt in `mm6_ske_claude/meshy/skull_smart_topology_v1` (read only), fitted to our neck, head joint and jaw joint (`scripts/head.json`).
The neck stub, the 7 cm nose tunnel, the torn socket backs and two nicks were cut out and closed; skull and jaw were thinned with weights by what can be seen (MeshLab), the 35 teeth are single lofted pieces, a dark body closes the mouth behind them.
2,090 triangles; the jaw stands 5 degrees open. Colour comes from the installed skull's 4K paint by nearest place, 85 % of its even dots removed, graded to the body's ivory; normals and shade are baked from the sculpt. Body, neck, clips, skeleton, ramps and
body maps are byte-identical to before (`head_proof.py`).

Dark paint (28 December 2026). Sockets, nose, mouth and the dark sheet are a warm dark brown, not black: `head.json` "hole" (rim 82, depth 34 to 35 of 255, both below the tier mask, so that all three tiers keep it),
`dark_floor.py` puts a soft floor of 24 under the creases of body and cutlass and under the darkest step of every tier ramp. Order: `head_col.sh` (`head_paint.py`, `dark_floor.py`, `tiermap.py`), `far_paint.sh`, `export_paint.py`, `export_far.py`.
All faces of the mouth's dark body get one light direction through the normal map (`head_paint.py`, "light from"), because the sun drew the edges of its panels at 1 m. Pictures: `dark_shots.sh` + `dark_sheet.py` (viewer), `dark_game.sh` + `dark_pics.py` (game).
