# mm7_m214, rebuilt by Astra under lead E (started 2026-12-26)

Brief: [astra_prompts/mm7/B12_mm7_m214.md](../astra_prompts/mm7/B12_mm7_m214.md). Task and reviews: [lead_messages/mm7_m214.md](../opus_wave/lead_messages/mm7_m214.md). Rules: [BATCH5_NOTES.md](../opus_wave/BATCH5_NOTES.md).

| | |
|---|---|
| Codex session | `01a2b070-abd3-7b20-b79d-54c17b9f300f` (gpt-6.3-astra, xhigh), also in `work/session_id` |
| Rounds | `lead_briefs/s<n>.md` -> `astra_run_s<n>.log`, `astra_last_message_s<n>.md`; started with `bash level_generation/creatures/opus_wave/astra_round.sh mm7_m214 <n> <prompt file>` |
| State | INSTALLED 28 Dec 2026 on the user's word: body e36afca9 with far levels, shadows and rows; old weapon files removed where new ones replace them; back-up in work/before_install |
| Installed | no. Nothing goes into `assets_dev` or `assets_source` until the user says so |

## Claude round, last: review points, far levels (current)

| Step | Script | Result |
|---|---|---|
| Mesh: neck, collar, elbow, strap, teeth, joints in the bow | `scripts/cr/refit.py` | `work/rig.npz` |
| Clips: string on the fingers, bow bends, way of the arrow, foot in Death | `scripts/cr/shot.py`, `steps.py`, `hook.py`, `swing.py` | `work/cr/clips.npz` |
| Both under the frozen UVs, weave, maps | `scripts/pt/relay.py`, `build.sh`, `twill.py` | LOD0 |
| Far levels 3,885 / 1,599 / 899 without holes, and shadows | `scripts/lod/far.sh` (`reduce.py`, `unwrap.py`, `maps.py`, `see.sh`, `line.py`); checks `cover.py`, `same.py` | `work/cand/mm7_m214.glb` |
| Gates | `scripts/tex/gates_c.sh` | `review/claude/stop_c/gates/` |
| Boards, game | `scripts/tex/stop_b.sh`, `levels.py`, `game.sh` | `review/claude/stop_c/` |

Faults and their repairs: `CLAUDE_FIXES.md` F46 to F55.

## Claude round, STOP B and STOP B2: paint

Candidate `ready/mm7_m214.glb`: near model only, 11,972 triangles, body atlas 2048 (1,001 px/m median), head atlas 1024 (1,663 px/m), 60 painted pictures in 15 sets, one shared texture set with region mask and ramps for the three looks. Not installed.

| Step | Script | Result |
|---|---|---|
| Renders for the painter | `scripts/pt/views.sh` | `work/pt/in/` |
| Painting, one view per picture | `scripts/pt/codex_repaint.sh <sets>` | `references_repaint/<set>_<view>.png` |
| Projection, skin borders, grade, GLB | `scripts/pt/build.sh paint [sets]`, settings `scripts/pt/tune.json` | `work/cand/mm7_m214.glb` |
| Boards | `scripts/tex/stop_b.sh` | `review/claude/stop_b/` |
| Gates | `scripts/tex/gates_b.sh` | `review/claude/stop_b/gates/` |
| Game, day and dungeon, beside the sprite | `scripts/tex/game.sh`, `game_board.py`, `game_colour.py` | `review/claude/stop_b/game_*.jpg` |

## Claude round, STOP A2 (mesh and clips, accepted)

Grey GLB `review/stop_a/mm7_m214_astra.glb`: 11,972 triangles, 68 joints, 10 clips, lengths as before (Attack 1.767 s, release at key 33 = 1.100 s). The Codex candidate with the rejected head is in `work/ready_codex_rejected/`.
Everything of this round is in `scripts/cr/`; pictures in `review/claude/stop_a2/` (STOP A in `stop_a/`), before and after in `review/claude/fixes/`, gate texts in `work/cr/gates/`. The accepted STOP A state is kept in `work/stop_a1/`.

| Step | Script | Reads -> writes |
|---|---|---|
| Base body | `mh.py`, `body.py`, `shape.json` | MakeHuman base mesh and targets (CC0) laid on the joints of `joints.py` |
| Joints | `joints.py` | `work/bind_c6/rig.npz`: elbow and knee moved to human proportions, all others kept |
| Face, skin | `face.py`, `face_ids.json`, `skin.py` | features, muscles, collarbones, navel; trunk after the native side view (`figure()`) |
| Hair, clothes, kit | `hair.py`, `dress.py`, `geom.py`, `kit.py` | scalp layer and about 40 locks; folds; bow, arrows and quiver from `work/bind_c6`, bow scaled by .952 |
| Game mesh | `low.py`, `build.py` | -> `work/rig.npz` |
| Clips on the new joints | `reik.py` | `work/bind_c6/stance.npz` -> `work/cr/clips0.npz` |
| Pinch on the shaft | `grasp.py` | -> `work/cr/pinch.json` |
| Shot | `attack.py` | `clips0.npz` -> `work/cr/clips.npz` |
| Hit, breath in Standing | `others.py` | after `attack.py`, same file |
| Stance, bow direction, free hand, corpse and end of the fall | `carry.py` | after `others.py`, same file |
| Legs 10 mm longer in mesh and clips | `tall.py` | always last; keeps the state before in `work/cr/rig_base.npz`, `clips_base.npz` |
| Only the clips again | `anim.sh` | restores the base state, then attack, others, carry, tall |
| GLB, gates, pictures | `stop_a.sh` | everything from `build.py` on (about 15 to 20 minutes) |

`joints.py`, `body.py`, `reik.py` and `grasp.py` run only when bones or base body change, in that order, then `stop_a.sh`. Measuring: `table.py` (thickness), `lengths.py` (heights), `trunk.py` (rows of the trunk), `bowsize.py`, `gap.py` (vest opening in every frame), `poke.py` (skin through cloth; run it after every change of a cloth), `string_cut.py` (string of the bow through arm or body). Pictures: `view.py`, `close.py`, `sheets.py`, `film.py`, `pairs2.py` (before and after of STOP A2; `pairs.py` belongs to STOP A, do not rerun it).

The arm shape of `build.py` (lines "arms" and "deltoid") and the leg shape are added after `low.py`; the detailed mesh for the bake needs the same functions.

### Limbs against the native bitmap
`../mm7_m214/native`, 1 pixel = 8.48 mm, Standing, equal height.

```
part                  view    sprite mm  model mm  diff %
thigh, low            front         188       171      -9   rows with both legs apart 8
knee                  front         141       141      -0   rows with both legs apart 13
calf                  front         130       128      -2   rows with both legs apart 11
calf, low             front         118       118       1   rows with both legs apart 7
shin                  front          72        73       1   rows with both legs apart 6
ankle, thinnest       front          67        69       2   rows with both legs apart 6
ankle, at the joint   front          65        68       4   rows with both legs apart 5
thigh, low            side      legs overlap in this view
knee                  side      legs overlap in this view
calf                  side          140       132      -6   rows with both legs apart 1
calf, low             side          138       135      -2   rows with both legs apart 7
shin                  side           88        88       0   rows with both legs apart 6
ankle, thinnest       side           82        86       5   rows with both legs apart 6
ankle, at the joint   side           97        99       2   rows with both legs apart 5
upper arm, middle     raised         97        80     -17   sprite views [98, 96]  mesh cut narrow/broad [68, 93]
above the elbow       raised         96        79     -18   sprite views [84, 107]  mesh cut narrow/broad [71, 86]
forearm, high         raised         82        78      -5   sprite views [84, 80, 81]  mesh cut narrow/broad [74, 82]
forearm, low          raised         64        58      -8   sprite views [62, 62, 67]  mesh cut narrow/broad [54, 63]
wrist, narrowest      raised         61        50     -17   sprite views [62, 53, 67]  mesh cut narrow/broad [42, 59]
upper arm, middle     front          74        80       8   hanging arm, aa0
upper arm, middle     side           74        80       8   hanging arm, ne2
above the elbow       front          74        79       6   hanging arm, aa0
above the elbow       side           64        79      24   hanging arm, ne2
neck, mesh cut narrow/broad ['88', '104']  sprite 93 to 100 (aa0, aa2)
```

Exceptions accepted by the lead at STOP A: the raised, flexed upper arm (sprite 97 mm, hanging 74 mm; a skinned arm does not swell), above the elbow (the sprite's own views differ from 64 to 107 mm) and the narrow side of the wrist (42 mm; a wrist is flat). Thigh and knee cannot be read from the side.

### Heights and lengths
```
Heights in Standing, rows of the native bitmap (1 row = 8.48 mm = .485 % of her height), floor 255.5; tolerance 1.5 % = 3.1 rows
point           native   model   rows  % of height
elbow R          121.0   121.1   +0.1         -0.1   bend of the bare arm: sa1 121, sa2 121, sa0 121
elbow L          122.0   119.6   -2.4         +1.2   sa0 122..125, sa1 120..123
wrist R          145.0   146.1   +1.1         -0.5   narrowest: sa0 145, sa1 144, sa2 146
wrist L          145.0   145.0   -0.0         +0.0   under the guard: sa1 145, sa0 145
fingertips R     162.5   161.2   -1.3         +0.7   sa0 163, sa1 162, sa2 162, sa4 163
fist L           159.0   156.1   -2.9         +1.4   lowest edge: sa0 159, sa1 159, sa2 159
knee R           196.0   195.7   -0.3         +0.2   crease behind: sa2 196, sa1 197
knee L           193.0   195.3   +2.3         -1.1   bulge in front sa2 192, sa1 191, crease 195
ankle R          245.0   246.1   +1.1         -0.5   sa1, sa2
ankle L          245.0   246.1   +1.1         -0.5   sa1, sa2
bones, mm: upper arm 258, forearm 230, hand to the fingertips 149; thigh 442, shin 431
free arm shoulder to fingertips on the sprite (sa0 with sa2): upper arm 293, forearm 221, hand 171, together 685 mm
crown row 51.2, native 49
```

### Trunk
```
front row 104 z 1.285: native 322  model 302  -6 %   bust, sa0 101..139
front row 116 z 1.183: native 297  model 273  -8 %   ribs under the bust, sa0 102..137, aa0
front row 124 z 1.116: native 263  model 254  -4 %   hem of the vest, sa0 103..134, aa0 107..137
front row 128 z 1.082: native 254  model 259  +2 %   waist, bare: sa0 103..133, aa0 106..135
front row 133 z 1.039: native 284  model 288  +1 %   trouser edge: sa0 102..135, sa4, wa4
front row 142 z 0.963: native 318  model 314  -1 %   hips: sa0 99..136, aa4
front row 148 z 0.912: native 330  model 331  +0 %   widest hips: sa0 98..137, sa4 120..158
side  row 104 z 1.285: native 290  model 272  -6 %   bust: sa2, wd2 (aa2, turned in the first frame of the shot: 318)
side  row 124 z 1.116: native 192  model 195  +2 %   hem: sa2, aa2 121..143
side  row 134 z 1.031: native 212  model 215  +2 %   trouser edge: aa2 116..141
side  row 148 z 0.912: native 250  model 239  -4 %   seat: sa2, ab2, ag2, wd2 242..254 (aa2: 276)
```

### Gates on this GLB
| Gate | Result |
|---|---|
| `check_glb` | no FAIL, 11,972 triangles, 27 primitives |
| Gait, four clips | all ok: walk up 2.8, side .6; run up 1.7, side 3.7, lean 6.0 |
| Arm spin | no `<<SPIN` |
| Open edges | 94 of 4.51 million rays (135 at STOP A); single rays, most at the back of the fur roll |
| Bow hand | .16 mm gap, 3.0 mm deep, the same in every frame of all clips she lives in; in the fall and the corpse, where the hand lies on the bow, up to 8.5 mm |
| String of the bow through arm, bracer, hand, chest, head, legs (`string_cut.py`) | none, every frame of every clip |
| Distance to the head in the shot | string 106 mm |
| Skin through cloth (sampled) | Running 9, Attack 37, all others 0; at most nine frames at one place, in the armpit and under the neckline |
| Floor | soles .3 mm in Standing, Hit, Attack; Walking -1.7, Running +3; corpse 2 to 8 mm above; bow -2.2 mm in one frame of the fall |
| Vest opening, widest frame, 1.16 / 1.22 / 1.28 / 1.34 m | 56 / 67 / 58 / 48 mm, before my work 57 / 85 / 59 / 60 |
| Clip ends against Standing | 0 to .37 mm |


Everything below this line describes the Codex rounds and is history, except the clip sources, the palettes and the row data.

**Codex round 6** · [Answers to Review 5, measurements and full proof index](review/stop_b/REPORT.md). The three files in `ready/` are the source candidate, a proposed patch for the three actor rows, and their SHA-256 manifest. The game used a private desktop cook. Nothing was staged or committed.

| STOP C | Final measurement |
|---|---|
| Mesh | 6,091 source vertices at full detail. 11,910 / 3,998 / 1,590 / 896 triangles including the bow, string and arrow. Shadows 1,200 / 1,000 / 600 / 350. |
| Motion | 68 joints, 10 clips, 411 keys. Minimum forearm section 85.94% of rest. Zero intersections in 1,372 head poses and zero holes in 19,824,689 rays. |
| Release | 1.100 s. At key 33 the arrow centre and socket coincide. At key 34 the held arrow disappears. The in-flight arrow has green fletching. |
| Paint | One shared pair of sets with the native cloth and hair ramps. Body 2048 at 75.2% coverage. Head 1024 at 65.1%. One nine-view Codex painting projected on the frozen head. No Meshy spend. |
| Engine | 651 actor descriptors across 189 models, 0 refused. The private copy showed the group, steps, shot, hit, fall and corpse on Emerald Island. |

**Visual assessment** · The painted strands, low brows and frayed cheek paint read best at eye level. In the low camera view the installed head still looks more mature. Wide-set eyes, the small mouth and narrow chin remain the main concerns. The profile shows more of the jaw corner, with a full throat below it. A few wisps fall on the skin and stay grey in tier C. See the [limits and full-size comparisons](review/stop_b/REPORT.md#visible-limits).

The GLB SHA-256 is `2790c34a3c0c7d7822a9439694d66f43c01fa2c3df786d0d5e326f158e5c7fb4`. The row patch SHA-256 is `6a6ba70f2e4ffbd9edcb4629c9c949b2793f2d48cce1d6d385e7461c112f473a`.

Before pictures from the game: `review/ingame/before*/`. Enlarged native bitmaps: `review/lead_native/`.

## Reference and scope
- Source of truth is the five native views, 215/216/217 and the lead's brief. All nine lead sheets and the five bar references reviewed. Build directly from the bitmaps. Reject the ornate quiver, cross-body strap, missing pocket and missing cheek strokes in the HD set. Keep both bracers by user direction. The single bright dot on the pack is treated as hardware. No gems. Use the head views for anatomy only.
- Live rows 247, 248 and 249 only, Elf Archer A/B/C, in worlds/mm7/models/actors.yml. No other YAML hits for body, bow or arrow across assets_dev including layers. Physical arrows on all three. No glow. Scale 119.54. B_Spine, B_Neck, B_Head, Socket_Arrow_Release. Live look is ±45° yaw and ±25° pitch. The candidate uses the approved ±30° and ±15° under review item 4. Old impact 1.10. Old strides 1.4323 and 2.4562. An earlier revision softened Hit. Review 1 asks for a stronger recoil on this build. The user specifically wants flat feet and space between the bow arm and flank.
- Use the house half-face and elf topology, recut around an athletic upper body. Adapt m154's hand frames in working handedness and use its read-only retargeted cache. Mirror once on input, keeping the final bow left. A static attachment cannot bend with the fingers. Bind the new bow into the skin for this pass and use a separate rigid arrow track. The two texture sets share the tier palette logic. No installation or staging.

## Construction and motion

All geometry in the project is in metres with +Z up, facing -Y. The head and torso start from the in-house pfem and m322 loop generators. Five tapered sections sweep over the forehead. The crown and nape share one continuous sculpted scalp. The five fringe tips and two temple tips tuck into it. A continuous base at the chest keeps the vest closed during the draw. The upper edges, armhole bindings and hem are raised rolls, the nape is a full collar and the front has two cords with four buttons. The hand pattern, axes and grip use m154 in its working handedness. The arrow cache and action logic are adapted locally, with no imported donor wrists. The studded case, stowed arrows and four bow joints and independent arrow are part of this skin. The new bow and arrow are embedded in the creature GLB. The proposed binding removes both legacy attachments and keeps Bow, Arrow and Socket_Arrow_Release. No generated HD master is used as a surface template.

| Clip | Source | Decision on this body |
|---|---|---|
| Standing | MM9 | Left foot 184 mm forward, turned out 32°. Weight on the rear right leg, higher right hip and a lower right shoulder. The LoMM take leaned back. Added breath, fingers and a weight shift. |
| Walk2 and Walking | MM9 | Lower knee than LoMM and no raised fist as in the other MM9 walk. Refit ground contacts and both arms. |
| Jog and Running | MM9 | Moderate flight and continuous body pitch. Refit the right arm to swing opposite the thigh at an 88° included elbow angle. The elbow opens outward on the backswing to clear the hanging feathers. Other run takes bounced or swung the bow too far. |
| Attack | Mixamo pair and hand solves | Only examined take with the reach to the pack, draw and recoil in sequence. RPG ready pose only covers the last part. Retained torso rotation and reconstructed both feet, both hands, bow, arrow and release. |
| Hit | MM9 additive | Chose a planted take over the larger MM9 and RPG reactions. Deepened the head and chest recoil, throwing the left arm outward. |
| Fidget | Authored | Both MM9 trials turn away instead of brushing the upper limb. |
| Death and Dead | MM9 and held last frame | Falls flat with the arms wide. The other take curls up. Kick both legs up and finish on the case with one raised knee. Left hand holds the bow all the way down. |

The two audition sheets record the comparison. Source identifiers are in work/donors.txt. Columns in the action preview use independent raw takes, before weapon constraints. The read-only library cache is in the archer sibling's work/donors. Scripted shape, rig, motion and candidate generation run in that order. The unpainted review uses one grey value per construction material, with a light/dark iris and pupil. The review in stop_b uses the painted sets and GLB variants.

## Review 5 and reproducibility

- Keep work/ready_stop_b3 and work/bind_b3. The first is the byte-for-byte B3 delivery checked before editing. The archived manifest contains absolute paths to the active ready folder. Check archived files by name against its stored hashes. work/bind_b3 holds the original B3 rig and two frozen UV sets. The B2 inputs stay available for the older construction in outline.py and tufts.py.
- scripts/head_c.py removes the nine raised crown pieces with their 18 charts, sculpts broad volumes into the scalp, fits the front tips, and rounds the scalp by limiting the change of adjacent face normals. The sculpt also narrows the lid opening, relaxes the shoulder slope, shapes the angle below the ear and recesses the throat. The surviving vertex weights and UV corners are unchanged. audit.py compares the node hierarchy, animation channels and sampler data to B3.
- The thief and cutpurse workflows use renders from the actual mesh. scripts/codex_all.sh prepares a single nine-camera sheet for this session. The original guide is work/repaint/input.png. The tip positions and jaw were refined after painting. The submitted prompt and painting are in references_repaint/CODEX_BRIEF.md and references_repaint/head.png. Reuse that sheet to reproduce this build. Re-rendering the guide is unnecessary for a rebuild.
- scripts/project.sh uses the cutpurse projection method adapted to this head. In scripts/project.py the landmarks refer to full sheet pixel coordinates. Depth and incidence weight the registered views, with the front supplying the eyes, brow, mouth and fringe. The profiles supply the cheek paint. The sides and rear quarters share the nape near the ears. The silver mask follows the painting across material boundaries and drives the three ramps. Unseen texels borrow from their own surface class in 3D. A fade at the neck retains the body tone. The intermediate is work/repaint/head.npy. Changes to the painting or the sculpt need a fresh projection.
- For a full rebuild use `bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m214_astra/scripts/rebuild.sh`. This enters lane E, checks early contacts, measures the cached layouts, projects the saved painting, bakes, reduces and packages. After a head-only change with body maps already baked, the Head argument skips the body bake. For the complete checks use step 5 below. For the STOP C game captures use `bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m214_astra/scripts/capture_c.sh`. This uses the installed baseline saved on the same cameras. Delete the disposable private game directory by absolute path after the tours. Check game_pairs.py frame choices against the new captures.
- review/stop_b holds the latest proofs. The three compare_* pictures are historical clay comparisons of A2 and B. Use the twelve tier rows to compare the live model, candidate and sprite at equal height. The retained B3 body has the two ties, white trim, slim leg, side pockets and paired bracers. The wider inner leg gap and the steeper bow in the standing silhouette remain intentional. The old gate and crease notes in the A2 section are historical.

## Construction and individual build steps

The frozen inputs, measurements and pose cache are local. Review 2 keeps the 68 joints and the accepted ten clips including the release at key 33, the lower recovery and the full fall. The recipe for the earlier clay is `scripts/stop_a.sh`. Do not rerun it on a painted candidate. The earlier audition and donor caches are still inputs if a new solve is requested. The A2 report is historical. The untextured GLB there records the B2 shape without paint. The STOP C audit uses the archived B3 delivery.

1. For the pre-freeze shape I ran the sculpt and bow generators and `scripts/prefreeze.sh` with the A2 `work/clips.npz` unchanged. The five fringe roots sink into a rounded cranial vault and fade into the scalp normals. A short lock hangs by each temple. The lowered upper lids, sharper nose and jaw, lip corners, smooth chest and scye follow the neutral mesh. The scye has an extra bend row. The trouser narrowing, irregular edges, collarbones, asymmetric folds, turned bracer cuffs, pack, broad vanes and separated pendants are in figure.py, legs.py, detail.py, sculpt.py and rig.py. A 34% left thigh and 66% pelvis blend keeps the tooth row and its tie moving together without crossing the leg during Death. Intermediate comparison crops stay in work/tmp for compare.py.
2. Run `bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m214_astra/scripts/freeze.sh` only to remeasure the cached atlas. It skips both saved layouts. The two original layouts are work/uv_Body.blend and work/uv_Head.blend. The frozen inputs are work/geo_Body.npz, geo_Head.npz, rig.npz and detailed.npz. See review/stop_b/bind.txt. The project copy of uv_atlas.py used PartUV, the seam pass and two 35 s Sparrow searches. Never replace a painted layout. The Blender files predate the rivet and lock edits. Keep work/bind_b3 as the authoritative input.
3. Rebuild the paint with `bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m214_astra/scripts/bake.sh`. AO comes from 64 directions on the subdivided bind by moving group. Surface sampling follows each texel's source triangle through all four Loop splits. The nearest covered texel refills the gutter after filtering. The head uses the registered painting. Cloth weave, stitches, scuffs, wood fibres, hide wear, wool twist and body freckles are applied in surface coordinates. The two 4K working rasters reduce to 2048 body and 1024 head colour, with 1024 relief, mask and ORM. Material class maps stay outside the GLB. Palette indices come from the five archived m214sa bitmaps. The cloth and hair ramps are calibrated to lit native cloth and hair samples in 215, 216 and 217. Retaining full cast shadows from those palettes made the cloth read as black speckles in the first test.
4. `bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m214_astra/scripts/distance.sh` reduces each closed piece before splitting head and body. The atlas for each level samples the nearest point of the same piece on the frozen bind. farmaps.py changes tangent frames for the relief. The package step can run alone via scripts/package.sh after a paint change. It exports the GLB and private row proposal and writes the digests. The files under ready are the only proposed deliverables. The body reduction protects the drawing elbow with a 102 mm radius at LOD3 for Fidget. LOD3 keeps the LOD2 case after the ray tests showed holes near the mouth. The whole string has 26 triangles at every visible level.
5. `bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m214_astra/scripts/finalchecks.sh` reads the finished GLB. The launcher writes gates.txt with input checksums, timestamps, both worker completions and the exit code. The review camera uses the GLB textures, the copied tier shader maths, skinned vertices, tangent maps and a studio light. Each full strip has the front above the same frames in profile. The overlay for the head limits rotates both joints. The separate Blender look pass shows its own lighting. The game captures use the native renderer. far_motion.py renders a separate running, shooting and falling strip per reduced level.
6. The installed baseline can be reused while the model and cameras are unchanged. For a fresh baseline run scripts/baseline.sh. Run scripts/capture_c.sh for the candidate. It cooks the proposal into work/cand, captures all tiers in the private game with VSync on and HUD off, validates the actor bindings, builds the comparison rows and measures the colours. The game shots use a slow tour (0.32×) and normal speed. Verify the selected shot indices in scripts/game_pairs.py after each run. Both entry points use lane E locally. Delete the private hardlink tree by its literal absolute path after the last run. Never edit a linked file. Use absolute paths and work/tmp for temporary files.

## Historical Review 1 and STOP A2

See [the point-by-point report and proof index](review/stop_a/REPORT.md). That round used the clay shown in the left or upper halves of the comparisons. The model has 11,990 triangles, 6,125 source vertices and 68 joints with up to 4 influences. All ten clips and the flexing bow are in the same GLB. The exported skin is checked at 411 keys. Full strip cells are 448 px high with up to six samples per row, matched front and side views, and framing fitted per pose. Use the fixed-coordinate logs to judge stride and floor contact. The hand cells are 320 px high. The back sheet shows the collar and case at rest, reach and draw in the chest frame. The death comparison uses five native poses.

- The named m154 quality reference showed a helmeted man. I followed the elf's native head for identity. Changes to the oval, brow, cheeks, mouth, ears and cap live in portrait.py, elf_head.py and sculpt.py. The mouth corner diagonals now have two faces per edge. shading.py supplies the smooth normals.
- figure.py and legs.py build the rolled borders, straight loose trousers, returned ragged hems, flatter pockets and connected toe pads. The two hip bags, short teeth, suspended feathers, studded curved quiver and broader flights are in the rig and figure sources. The case sits against the vest without pegs. Its bottom ends near the cropped hem to clear the waist when she arches. The shorter look range keeps her hair clear. bow.py supplies the heavier recurve and horn tips.
- clips.py retains the solved roll at the beginning and end of the shot, lowers the recovery and strengthens Hit. During Death the bow stays in the grip and the case follows B_Spine1. The left knee stays up. The raised leg, hand roll, quiver, bow and ground contacts are solved together.
- Run scripts/shoulder.py once per fresh rig after solving the clips. This redistributes weights at short edges of the armholes, jaw, hip and right fingers, then fits the separate rolls to the skin. See shoulder.txt and weight_solve.txt. The trace compares posed and bind edges longer than 2 mm. Each arm has two extra joints, Elbow and Radius, to share flexion and pronation. measures.py tracks 27 sections per side every 10 mm from 30 mm above the elbow through 230 mm down the forearm. It follows the bind cut through the skinned mesh and measures its minimum span in its best-fit plane. In A2 the minimum across all 411 keys was 91.68% of rest. The latest measurements above supersede it.
- scripts/detail.py applies four Loop subdivisions before relief. Each triangle has 256 children. work/detailed.npz holds the neutral bake mesh in metres with vertices v, indices f, material ids mat, material names mats and the parent triangle index source into work/rig.npz. B3 has 1,536,154 vertices and 3,072,000 triangles. The relief includes vest thickness, rolled borders, strand flow, face lines, knuckles, nails, cloth folds, wool and leather. The same operations on the first standing pose produced the detailed views. The detailed mesh itself needs no UVs because every child has its parent triangle.

## For the lead — regression case

Keep ids 247, 248 and 249 and node Elf at scale 119.54. Standing 2.400 s, Walk2 1.100, Jog 0.700, Attack 1.767 for melee and ranged, Hit 0.600, Fidget 2.800, Death 1.200, Dead 1.000. Preserve Walking and Running as equivalent aliases for Walk2 and Jog. Impact remains 1.100 s at key 33 of the 30 Hz timeline. The wind-up runs at 1.100 / 1.125 = 0.97778× native speed. The private candidate uses stride_length 1.537 and run_stride_length 2.341. Use ±30° yaw and ±15° pitch for the two-joint look. No dedicated diagnostics case names this model. Use the all-world actor validation command on the private mount. Verified the three descriptors against m215s, m216s and m217s with palette ids 215, 216 and 217. The three looks are m214_a olive brown and blond, m214_b green and white, m214_c red and auburn. Cheek marks are paint.

## Gate adaptations

- GLB, floor and gait scripts read the explicit candidate. The two gait aliases share identical samples. The torso proximity script retains its projected signed-distance heuristic. Its warnings are compared with actual triangle overlaps in the independent touch report. The nearest-centroid heuristic can flag vertices facing the underside of an open region of the torso selection even when the real surfaces have a gap.
- The attack trace uses the socket and a nock at −386 mm and point at +416 mm in arrow coordinates. A projectile launch has no sword-edge strike. The angle data outside of visible frames represents the hidden attachment. The arrow vanishes from the model while the projectile would be in flight.
- The cloth trace selects thigh skin relative to the hips and the rigid pack relative to the upper spine. The case remains rigid on the chest even in Death. touch.py checks that relative transform and the grip transform on every key. It reports both the projection on the open chest selection and actual vertex depth inside the connected torso, and distinguishes contact with sewn armhole rolls from contact with the torso panels. There is no skirt. See-through accounts for the arrow's scale channel. The Blender head check turns the standing head. The triangle check also turns both joints together at all four corners for every living key.

After rebuilding, refresh the report measurements and digest, inspect all proofs, then run `python3 -B /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m214_astra/scripts/verify_b.py`.
