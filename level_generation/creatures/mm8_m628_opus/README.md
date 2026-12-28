# mm8_m628: skeleton archer (MM8), hand-built in Blender

**INSTALLED 28 December 2026 on the user's word** (`opus_wave/install_leadg.sh`), with the old clip names kept as second names for published mods. Way back: `work/before_install/`. Every "not installed" below is older.

Worker project of lead G. Task: `opus_wave/lead_messages/mm8_m628.md`; rules: `opus_wave/waves/RULES.md`.

| Step | State |
|---|---|
| STOP 0: study, measurements, bow with mechanism, donor auditions, plan | accepted 2026-12-26 |
| STOP 0b: bow round 2, attack round 2, all clips solved on the proxy, contacts and gates | accepted 2026-12-26 |
| STOP A: body in grey, game mesh, final rig, every clip on the real body | accepted |
| STOP B: UVs, bake, paint, tiers, rows | accepted in the main 2026-12-27 |
| Three panel rounds | done 2026-12-28 |
| Far levels | shapes accepted 2026-12-28: 3,885 / 1,563 / 774 |
| Dark paint, final bakes, `ready/` | done 2026-12-28, not installed |

Tiers: A (172) green breeches, B (173) blue-violet, C (174) red; nothing else changes. A and B are drawn at 1.2, C at 1.0. 1 px of the sprite = 8.518 mm.

## Recognisable from 10 m

1. Two halves: his right side is dressed in black leather, his left side is bare bone.
2. Long black glove to above the elbow on the right arm; bare upper arm and two forearm bones on the left.
3. Tall black boot with a flared cuff on the right leg, separate shoe, ring at the ankle; bare shin and foot on the left.
4. The bow is a machine: red drilled grip pieces, brass rings, brass wheel with a hook at each tip, crossing strings, as tall as he is.
5. Fan of pale spare arrows in front of the lower limb, points in a small steel dish.
6. Rusty mail coif, close to the head, with a blunt peak hanging over at the back and a collar over the shoulders.
7. Narrow pale skull with a long face, dark sockets, a straight closed mouth. He does not grin.
8. Sleeveless brown leather coat to the thigh, brass buttons, big round belt buckle, bloody tear over the breast, ribs in the round arm holes.
9. Coloured breeches to the knee (tier colour), two steel-blue bands on the right thigh.
10. Slanted crouch: boot far behind, bare shin in front. The shot is a deep lunge with the bow arm straight at the victim.

## Measurements

`scripts/measure.py` solves the joints in 3D from five views of two frames (mean error 1.1 and 1.3 px) and measures thickness from the raw bitmaps: `review/stop0/limb_table.txt`, picture `joints_on_sprite.png`.
Lengths used: upper arm 275 mm, forearm 264, thigh 432, shin 447, ankle height 112; hood top 1.70 m in the crouched stand, about 1.84 m upright.
Hips and the left shoulder are hidden by cloth or the body, so single segments scatter by up to 10 px between the two frames; the lengths are means, the arm rounded by hand.

## Decisions

- **The bow is part of the skin**, with 13 joints of its own. The engine draws an attached file as a rigid static group; limbs, wheels and strings could not move.
- `scripts/bow.py` builds it (2,359 triangles with the arrow he takes) and `pose(nock)` solves the mechanism: each limb bends as far as its string asks for while the wheel pays out steadily. Full draw 606 mm from the grip: wheels turn 72 degrees, limbs bend 26 (upper) and 19 (lower), spread evenly over the whole rod by two joints each, tips come from 1.41 to 1.28 m. The sprite's limbs do not bend at all; that is a wanted improvement.
- Grip pieces have three round (eight-sided) holes right through, wheels are 18-sided. Paint: plates light grey steel, wrapped, with raised ridges; limbs orange-red, brighter than the dark red grip pieces; brass rings, claws and wheel rims.
- Two strings cross and meet at the Nock joint; keep that ring of vertices at every LOD. Strings are 13 mm thick on purpose: the installed one cannot be seen.
- The Arrow joint rests as the sixth arrow in the clip (scale 0.61), grows to full length while he takes it, disappears at the release and comes back during the recovery.
- The body steps back into the lunge as in the sprite: the left foot stays where it is, the right boot lifts and lands 0.64 m further behind.

## Donors (keys; the clip names are only in `work/donors.txt`, git-ignored)

| Clip | Choice | Why |
|---|---|---|
| Attack | own keys from the sprite's eight poses (`attack.py`); body momentum from att_j and att_h (humanoid set, bow), hand rhythm from att_a and att_c (Mixamo) | 13 auditioned. No donor takes the arrow from the bow, none steps back. att_j and att_h have the lunge and real hip work; att_a to att_c have clean arms on dead legs; att_m (LoMM) is a reload, not a draw |
| Standing | sta_e, sta_d (MM9 skeletons) | exactly this stance: boot behind, bare shin in front; arms and bow solved |
| Walk | wal_c (MM9 skeleton), hips lower, trunk bent forward | same rig as the stand; wal_a, wal_f to wal_h crouch far too deep |
| Run | run_a | flat stance and a real flight phase; run_c (STOP 0b) never stood flat, run_b too low |
| Hit | hit_a (MM9 skeleton) | bends far back over bent knees, glove flies out, then bows forward: the sprite's hit |
| Death | dea_b (MM9 skeleton), left leg higher as in dea_g | sits down backwards, legs up, bow held in front, ends on his back; bow laid flat by our solve |
| Fidget | legs and trunk of sta_e; glove strokes the upper limb, solved; fid_c for the arm's rhythm | no donor does this |

## Clips

Bow first in every clip: grip point and axis are keyed in sprite pixels, the bow hand holds with a solved wrist, elbows come from poles whose swivel is smoothed (`scripts/solve.py`). `scripts/clear.py` measures bow, strings, arrow and arms against the convex pieces of the real body (`work/rig_real.npz`) on every frame and pushes the bow out. `scripts/final.py` then adds fingers, forearm twist, skirt and hood.

| Clip | Seconds | From |
|---|---|---|
| Attack | 1.33, release .90 | eight sprite poses, hips and chest momentum of att_j and att_h between them; arrow in the hand at .20, on the string at .47, full draw .77 to .90 with a small tremble |
| Standing | 2.0 | sprite stand, breathing of sta_e; the right hand is a fist as in the sprite |
| Walk | 1.2, stride 1.36 m | legs and trunk of wal_c with steps at 80 %, bow swing from the sprite's eight frames |
| Run | .90, stride 2.34 m | run_a with steps at 55 %, hips higher, trunk leaning forward, flight phase; run_c (STOP 0b) had no flat stance |
| Hit | .87 | six sprite poses, momentum of hit_a |
| Death, Dead | 1.4, 1.0 | sprite poses; left leg falls with the hip; the bow lands on his LEFT, the sprite lays it across his right side out of the arm's reach |
| Fidget | 2.4 | sprite: glove strokes the upper limb up to the wheel |

Socket for actors.yml: node Bow, offset [-0.035, -0.030, 0.0835] in the bow's own axes (his left, back, up): the arrow's line where it crosses the grip. Impact .900. The arrow's scale track steps to 0 at .900 s.

## Body

Detailed parts are sculpted fields (`geo.py`, `sdf.py`, `bones.py`, `skull.py`, `cloth.py`), 3.2 million triangles; the game mesh is made with them, part by part, in `work/s_*.npz`.
Game mesh 11,807 triangles: skull and jaw 1,292, hood 873, ribs and spine 1,118, coat and belt 1,600, arm bones 546, bone hand 864, glove 806, breeches and boot 1,159, left leg 456, left foot 734, bow 2,359.
78 joints: 65 for the body (30 finger joints, 2 forearm twists, 8 skirt strips, hood peak, hood collar) and 13 for the bow. At most 4 influences.
Rigid: every bone and all bow parts except limbs and strings. Blended: coat, hood, breeches, glove, boot shaft. Joints are closed by dark cartilage pads; hood, coat, breeches and glove have dark linings with closed ends.
Skirt: eight strips swing as pendulums, then `clear_skirt` turns them, as little as possible, until the real cloth lies outside the real breeches on every frame.

## Limb table and gates

`scripts/model_table.py` measures the final mesh like the sprite: `review/stopA/limb_table.txt`. 31 of 34 thicknesses and 10 of 11 heights are inside the limits (the left forearm, -16 %, only because the difference is less than one pixel). The rest:
- coat depth at the breast +12 % (one pixel over): the ribs need the room;
- right upper arm bone 32 mm against 44: the sprite draws the same bone 28 mm thick on the left, both arms use one bone;
- right fist wider than the sprite's: five gloved fingers need it;
- right knee joint 3 % lower: the sprite's knee was read at the boot's cuff, and the cuff itself lies on the outline.
Gates in `review/stopA/gates/`: both gait gates, motion scan, skirt wobble, cloth motion, energy, see-through, look corners.

## The attack against the eight questions (REVIEW_PANEL.md, 2 A)

1. **What is it?** A bow shot at the player. The bow rises from the first frame (0.03 to 0.09 m per frame), the glove takes an arrow from the clip at .20 s, nocks it at .47 s and draws. After half a second it reads as an archer aiming at you.
2. **Wind-up.** The draw is 424 mm, 335 mm of it by the back: the right shoulder moves away from the grip, the elbow ends level behind the arrow, the chest is turned, the bow arm is straight to 4 degrees.
3. **Path** (`review/stopA/4_attack_paths.png`). Bow hand: one curve up and one down to the shoulder, then still. Draw hand: one loop, down to the clip, up to the string, straight back. From frame 15 the arrow's point comes down in one curve in front of the victim. Its fastest moment is frames 8 to 12, where the arrow swings up from the clip.
4. **Rotation.** The arrow's angle off the victim falls 39, 37, 34, 29, 24, 19, 12, 5, 1 degrees and stays at or below 1.2 for the last six frames; at the release .45 degrees.
5. **Grip.** Four fingers and the thumb are closed on the grip by contact in every frame. Three gloved fingers hook the string, the arrow lies between the first two; they open within one frame of the release.
6. **Weight.** Fastest moment in the draw: turn of the pelvis .47 s, hips back .63, string .63, chest and shoulder blade .67. The left foot stays where it is, the right boot lifts and lands 0.64 m behind. After the shot the glove runs on backwards, then he steps back into the stand.
7. **Through something?** Only the string: 6 mm into the bow forearm at frame 5 and at 32 to 33, when it changes sides. From the victim's eyes the bow covers the face in frames 13 to 17, as in the sprite.
8. **Release.** The arrow disappears at .900 s, 0.0 mm beside the socket line, straight at the victim.

## Better than the installed model

- Bow and draw: limbs bend, wheels turn, strings are 13 mm thick and meet at the fingers. The installed string is a hairline.
- Head: a coif of mail with the overhanging peak and a collar on the shoulders, instead of a folded woolly cap and scarf. A narrow skull with a real jaw.
- Stance: the slanted crouch of the sprite; the installed model stands upright. The attack moves from the first frame and steps into a real lunge.
- The two halves: black glove and boot against bare bone, readable at 150 px. On the installed model both arms and legs look alike.
- Hems are clean cuts with 5 mm of thickness, no paper teeth.
- Two separate bones in forearm and shin, joints that touch, a hand that really closes round the grip.

## Dark paint (28 December)

The insides of the holes were painted nearly black (`review/dark/before_after.png`). `scripts/holes.py`, called last by `compose.py`, numbers in the last block `holes` of `tune.json`:
- linings (hood, coat, breeches, glove, chest wall, mouth): from the rim into the depth by the distance to the lining's own open edge, in the hue of the material; soft rows of rings in the hood; the inside of the breeches takes the tier's colour through the region mask;
- sockets, nose, jaw: the baked shade is the depth, bone brown; the older second factor (`skull_dark` x .1) is gone;
- everything else: a soft floor per material; glove and boots with a softer curve, so the folds stay. Head faces that look down get lighter paint, because no light reaches them; on the body that is kept small, it shone on the corpse;
- ramps are computed from the paint before this step and are byte-identical to the old ones.
Seen in the viewer (share of the figure below 16 / 32): head from the front 8.8 / 15.2 % before, .02 / 1.4 % now (`review/dark/numbers.txt`). Pictures and numbers: `dark_view.py`, `dark_shots.sh`, `dark_sheet.py`, `before_after.py`, `dark_game.py`.

## Far levels

`far.json`, `far_geo.py` (shapes), `far_uv.py` (own charts), `far_bake.py` (own textures from LOD0; `far_gain.json` lifts single linings), `export_far.py`. After a paint change only `far_paint.sh 3 2 1`, then `export_far.py` on the LOD0-only file.
What breaks one step lower: `review/far/5_limit_lod1_3385.png`, `8_limit_lod2_1297.png`, `8_limit_lod3_702.png`. All levels in the shot at real size: `7_all_levels_real_size.png`. Numbers: `review/far/numbers/`; brightness of the holes at every switch: `far_holes.py`.

## How to run

`V=../claude_shared/gltf_venv/bin/python`; Blender steps through `scripts/bl.sh "<script args>" ...`
1. `measure.py` 2. `$V bow.py`, `$V bow_pose.py`, `bl.sh "bow_shots.py"`, `bow_vs_sprite.py` 3. `$V proxy.py` 4. `bl.sh "donors.py"`, `$V audition.py`, `bl.sh "film.py work/aud.npz review/stop0/<name> <keys>"` 
6. Body: `py.sh "cloth.py coif"` style calls (`skull.py`, `bones.py arm|hand|leg|foot|trunk`, `cloth.py coif|coat|legs|glove`), `$V rig.py` 7. `solve_all.sh [clips]`: control clips, final skeleton, `work/body.glb` 8. `check_all.sh`: the same plus table, gates and holes 9. `stopa_all.sh`: every picture of STOP A
