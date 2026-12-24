# mm8_m472: the MM8 necromancer, rebuilt by hand

An old, stern man with grey-violet skin, long white hair, a polished muscle cuirass and a black robe with trumpet sleeves. Modelled in Blender from scripts (`scripts/`), no Meshy (0 credits).
Status: **installed by the lead on 24 Dec 2026**. After that the belly of the plate was changed at the user's wish: **private candidate, not installed, waits for the lead** (section "Belly of the plate"). The numbers in the next three lines are the installed file's.
- `export/mm8_m472.glb` = `assets_source/worlds/mm8/models/mm8_m472.glb`, sha256 `517f11fd8a108e62915e227f7a8920e79fc41f55548f362b1d698354f246fabe`, 14,996,592 bytes.
- Triangles 11,964 / 5,065 / 2,148 / 1,227 (LOD0 to LOD3), shadows 1,600 / 1,600 / 849 / 499, 105 joints.
- How to go back to the old model, and how to rebuild this one: `HANDOFF.md`.

## What the sprite says, and what was decided
- Proportions: about 6.9 heads; robe hem about .28 of the height wide, floor-length, the shoes show only in the death. Cuirass .33 m wide at the straps, .29 m at the waist, ends at 1.00 m in a double roll;
  chest and belly muscles, side ribs, shoulder blades and a spine groove; round raised neck rim; two rims at each arm hole.
- **Moustache: no geometry** (lead, STOP A review). The sprite shows a pale ring round the mouth and a pale chin: folds from nose to mouth and the chin are modelled, very short white stubble is painted there later.
- Head: old (furrows beside the nose, bags under the eyes, hollow cheeks), against the smoother HD masters. Centre parting with a dark line, the hair low over the temples and over the ears (the master's pointed ears are
  an invention), in one mass down to the shoulders, where it rests on the plate beside the neck; the back hair lies on nape and back plate and ends in a point between the shoulder blades. Brows flat in the ridge.
  The eyes are one solid glow without a pupil.
- Cord under the roll, knot in front, his right end shorter (skull at mid-thigh), the left one longer (skull at the knee).
- Stand: chest out, his right forearm at chest height, palm up and forward; the left arm lower, back of the hand up, fingers hanging.

## Parts
`low.py` writes the game mesh. The cuirass with its rims, the cord ring and the knots hang rigidly on one joint (`B_Spine`): the metal cannot bend and the cord's roots cannot slide on it.
Hair, sleeves, robe and the cord's ends are joint chains (`cloth.py` simulates them and then corrects them on the real mesh).
**Head turning:** the engine puts half the turn into the neck and half into the head. In the GLB the first back-hair joint hangs on `B_Neck`, the two lower ones on `B_Spine` (`RIDE` in `rig_mesh.py`),
and what lies on the shoulders is weighted to `B_Spine`, so the hair stays on the plate while the head turns. These joints therefore have translation tracks.
The robe's lining (hem to shin) uses the outer cloth's own points turned inside out, so no fold can cut through it; a black ceiling closes it above the boots. `Collar` is the robe's collar between neck and neck rim.

## Donors
| Clip | Trunk, legs and timing | Why |
| --- | --- | --- |
| Attack, Cast, Hit, Fidget, Running | robed caster donor | the only robed caster who gathers with both hands and throws forwards; same rig family |
| Walking, Death | robed walker donor | calm robed walk; falls on his back |
| Standing | own | the sprite's stand |

Two other robed donors were auditioned and dropped (fist fighting, too sporty). Arms and hands are authored in the sprite's gestures on the donors' timing. Names of the donors and their clips: `work/donor_clips.json`, never in git.

## Gates
`gate.py` (every frame on the mesh), `look_gate.py` (head at the full look limits), `chin_gate.py` (neck against jaw), `holes.py` (traces see-through places by part, with pictures), `checks.sh` (seconds, both gait gates, check_glb, see_through, look_check). `full.sh` runs the first three after a rebuild.

Final result (2026-12-24, 11,964 triangles, 105 joints):
- `gate.py`, 4 over their limits: Attack, Cast, Fidget, Hit, Running, Standing clean; Walking the cord 5 mm in the robe for one frame (at the limit of 5); Death: hair 9 mm in the back plate for one frame (limit 8), shoe 4 mm through the robe for one frame (limit 3), hem 6 mm in the floor for four frames while he lands (limit 4).
- `look_gate.py` (yaw 25, pitch 15): no hair in the plate over the limit; neck 2 to 4 mm in the neck rim (limit 1) in Cast, Fidget, Hit at the corner of both limits. `chin_gate.py`: clean.
- both gait gates exit 0; `check_glb.py` no FAIL; `see_through.py`: see `HANDOFF.md`.
- The neck rim is a closed roll: `gate.py` and `look_gate.py` measure its depth from the roll's centre line, because the sign of the nearest face is arbitrary at its edges (it reported 49 mm for points in free air).

## Death
`drape.py` is the last step on this clip and runs once, on the clip as `clips.py` writes it. The feet roll outward, and the skirt joints are solved frame by frame against shoes, shins and floor, so that the front hem lies closed over the ankles with the shoe tips showing. It also takes the stretch out of the left sleeve and lays cords and back hair down.

## Paint
- UVs: `uv.py`, frozen in `work/frozen/` (never run it again). Body 2K, 70.1 % of the atlas; head 1K (skin, hair, brows, eyes), 63.0 %.
- Skin, hair, plate, rims, hands and skulls are painted from views of the clay model (`references_repaint/`, brief in `CODEX_BRIEF.md`), projected back (`project.py`, `merge.py`).
- Robe, sleeves, border, cord and shoes are computed in the cloth's own coordinates (`patterns.py`, 13 vector signs in `signs.py`), so no sign is cut by a seam. The large signs on the front sit where the sprite has them.
- Tiers: one shared texture set, a region mask for signs and eyes, ramps from the native palettes (A green, B blue, C red). Skin, hair, metal, cord and cloth are the same in all tiers, as in the sprite. The eyes also glow (`emission.py`).
- Skin: pale lavender, about a fifth lighter than at STOP B (red channel in the game: face 116 against 97, sprite 107; hands 107 and 99 against 90 and 85). A version at 120 had a chalk-white chin and lip.
- The stubble on chin and upper lip stays pale but not white: `stubble` in `tune.json`, its `knee` flattens the brightest skin.
- Two slits in the painted hair at ear height are covered with the lock above them (`slits` in `tune.json`; colour, normals and occlusion). On the back of the robe the lower of two equal faces is a pentagram (`BACK` in `patterns.py`).
- `tune.json` holds every colour target; `build.sh compose` applies them (about 30 s).
- The forearm's skin fades to the colour of the lining 9 to 17 cm behind the wrist, so its end cannot be seen in the bell.

## Belly of the plate (after the install, 2026-12-24)
Six wide, flat muscles in three rows (the top one the tallest) instead of eight cushions with ribs, below them one smooth field, as in the sprite. Everything is in `scripts/belly.sh`; pictures `review/D_*.png`.
- The game mesh itself carried the old muscles (about 10 mm), so 291 of its vertices were moved, at most 8.5 mm (`belly_low.py`). Triangles, UVs, joints, weights, skeleton and all nine clips are the installed ones on every level; `belly_same.py <old> <new>` prints it.
- Normals and occlusion are baked for the plate only and laid in on the triangles that changed (`belly_bake.py`, `belly_maps.py`). The paint is new from the chest crease to the waist roll and runs into the first paint between 64 and 104 degrees round the flank (`belly_paint.py`, painted views in `references_repaint/belly/`).
- `belly_outside.py` counts changed texels outside the belly in the maps, `belly_far.py` in the far atlases.

## LODs
| Level | Triangles | Shadow | Textures |
| --- | --- | --- | --- |
| LOD0 | 11,964 | 1,600 | body 2K, head 1K |
| LOD1 | 5,065 | 1,600 | as LOD0 |
| LOD2 | 2,148 | 849 | own atlas, body 1K, head 256 |
| LOD3 | 1,227 | 499 | own atlas, body 512, head 256 |

`lods.py` collapses LOD0 (`qem.py`). The far textures are read part by part from LOD0 (`transfer_far.py`), with the eyes drawn 1.3 and 1.5 times larger. At LOD2 and LOD3 the waist cord and the neck rim are not collapsed but built as closed rings with half the rows (`ring()`); chin, nose tip, parting and both ends of the hanging cords have high weights; the face's far normals are drawn towards the coarse surface, very bright skin is capped and the nostrils are not read, or the chin gets a white wedge and the nose tip turns black.

## For the lead: regression case
`mm8_necromancer_actor_models_keep_tiers_and_dual_cast` in `game/outdoor/HeadlessOutdoorDiagnostics.cpp`. The values are read from the installed GLB by `scripts/case_values.py`. The case itself was not changed or run here.

**Must change**
- Skirt bone: `Robe_00_3` does not exist any more, use `Skirt0_3`.
- Clip lengths in seconds:

| Clip | in the case | now |
| --- | --- | --- |
| Standing | 2.0 | **3.0** |
| Walking | 0.8 | 0.8 |
| Running | 0.8 | **0.5** |
| Attack | 1.5333333 | **1.5** |
| Cast | 1.5333333 | **1.6** |
| Hit | 0.5 | **0.6** |
| Death | 1.9 | **1.75** |
| Dead | 1.0 | 1.0 |
| Fidget | 1.5 | **3.0** |

**Stays**
- Body node `Necromancer` with three further levels; one asset for all three tiers, no attachments.
- Sockets `Socket_Palm_Left` (on `B_L_Hand`), `Socket_Palm_Right` (on `B_R_Hand`), `Socket_Eye_Left`, `Socket_Eye_Right` (on `B_Head`); finger bone `B_R_Finger42`.
- Tiers: ids 55, 56, 57 = `Necromancer (monster) A`, `B`, `C` = variants 1, 2, 3 (`necromancer_a` green, `necromancer_b` blue, `necromancer_c` red).
- Bounds: standing height 192 units, limit 3. Posed in Standing the mesh is 191.0 units high, in the rest pose 192.6 (scale 112.985807685359).
- The spell uses the clip `Cast` and starts between the two palms.

The case has no joint count; if one is wanted, it is 105 (skin `NecromancerRig`).

In `actors.yml` since the install: `walking: Walking`, `run: Running` (before `Walk2`, `Run2`), stride_length 1.24 (1.55 m/s), run_stride_length 1.6 (3.2 m/s), impact .67 for both attacks and .73 for the cast (before 1.0). Scale and look limits (yaw 25, pitch 15) are unchanged.

## Flaws left
- Death, while he lands: hair 9 mm in the back plate for one frame (limit 8), one shoe 4 mm through the robe for one frame (limit 3), hem 6 mm in the floor for a few frames (limit 4). Walking: the cord 5 mm in the robe for one frame.
- At the corner of both look limits the neck sinks 2 to 4 mm into the neck rim in Cast, Fidget and Hit.
- Hair on his right: a tick of a few pixels at ear height.
- LOD1: the upper waist roll shows a few dark dashes from the side.
- LOD2 and LOD3 at close range: a small angular step at ear and jaw, dark specks in the side lock. LOD3 also has ragged shoulder rims, a broken waist roll, blocky skulls and small signs that are only dots.
- The hanging cords are thinner than a pixel at LOD1 and LOD2 distance and break into dots. The signs do not flicker.
- Textures: head atlas 63.0 % full (target 65), texel density spread 2.96 on the body and 1.93 on the head (target 1.3); accepted by the lead.
- The skin is a fifth lighter than at STOP B; the review had asked for about a quarter.
