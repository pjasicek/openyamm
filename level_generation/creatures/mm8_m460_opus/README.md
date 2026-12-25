# mm8_m460: the MM8 cleric of the Sun with staff, rebuilt by hand

A calm, severe man with glowing yellow eyes, long hair, a high horned collar, a sleeveless robe open to the belt and a staff taller than he is. Modelled in Blender from scripts (`scripts/`), no Meshy (0 credits).
Status (25 Dec 2026): **finished, reduced and ready for the install (`INSTALL.md`, `proposed_rows.yml`); nothing installed yet.** User, 25 Dec: may be installed after the reduction; the lead installs.

| Step | State |
| --- | --- |
| body, face, hands, robe, collar, hair, staff | done, 11,986 triangles + 962 for the staff; the game's LOD0 is lightened to 10,800 |
| rig (85 joints, at most 4 per point), clips, cloth | done |
| mesh gates, gait gates, plain GLB | done, open points below |
| UVs, bakes, paint, tiers, eye glow | done |
| levels 10,800 / 3,399 / 1,443 / 873, shadows 1,193 / 992 / 593 / 343, staff 962 / 338 / 191 / 155 (before the reduction 11,986 / 4,900 / 2,193 / 1,292, 1,592 / 1,242 / 842 / 493, 962 / 500 / 319 / 319) | done |
| candidate in the game (`candidate.sh`, `stop_b_game.sh`) | done, pictures `review/B_*.png` |
| install | prepared (`INSTALL.md`, `proposed_rows.yml`, written by `install_list.py`); the lead installs |

## What the sprite says, and what was decided
- Eyes: whole eyes one bright yellow, no iris, with real lids; the glow map (`emission.py`) comes with the paint, for the eyes only.
- Collar: one curved sheet with thickness, two curled horns, rolled pale rim. It is stiff and moves with the chest; the cloth and skin at its foot go with it.
- Hair: centre parting as a groove over the crown, single strands at the front edge, combed back, two wavy locks on own chains in front of the chest; the back hair goes down inside the collar and is weighted from head to chest there.
- Bare feet, not the masters' shoes. Belt of beads, not the masters' buckle. Front cloth: point with stones growing downwards, two long cream strips, two shorter pairs behind.
- The staff stands on the ground beside him in Standing, Hit and Fidget and is carried in walk and run. Joint `Staff` hangs on the right hand; in Death it gets its own path from the moment the hand opens (0.94 s) and tips over at once, 0.64 s to the ground.

## Parts
`low.py` writes the game mesh. Skirt: ten chains of three joints; front cloth: three chains that move as one sheet and lie on the skirt; locks: two chains of two joints (`cloth.py` simulates them and corrects them on the real mesh).
The top has a lining at all openings, closed against the skin, so nobody looks into it; inside the armhole the side of the trunk is one dark lid (`rig_mesh.py`). The covered skin is drawn in by 7 to 13 mm and takes the weights of the cloth over it; the front edge of the armhole hangs on the chest alone, so that an arm crossing it lies in front of the cloth (`rig_mesh.py`).
Death: no cloth simulation can hold the fallen robe, so `cloth.py: fall()` lets every robe bone fall like a stick until it rests on calves, feet or the ground: front under the shins, back over them. The feet stay bare behind the hem; a knee that would sink into the floor turns outwards (`splay()`). Behind, the robe is one sheet over the calves whose chains at 125 degrees come down to the ground beside the feet; the two layers at the corners lie 4 cm apart.
The donors carry the neck about 20 degrees further back than this body; `clips.py` turns it 15 degrees forward and keeps the head's direction. Without that the throat came through the chin.

## Proportions after the freeze
`warp.py` (`SET`) is one deformation of vertices, normals and joints for all levels and shadow meshes; topology, UVs and bakes stay. Head with hair 10.5 % larger about the neck joint and the crown rounded; shoulders, caps and shoulder joints 10 % narrower, fading out at the waist, arms as long as before; staff shaft 1.5 times as thick (radius 14.5 -> 21.5 mm) and its tip level with the hair; armhole closer to the arm, the covered skin under the caps up to 12 mm lower. Game scale 104.9; the finished model stands 186.0 units high in Standing (the regression case expects 188, 3 units of room).

## Colour
Robe: red base under a fine weave (`weave.py`, block `weave` in `tune.json`): strokes 20 mm long and 2.5 mm wide in two crossing directions, set evenly in space 7 mm apart, so there are no patches and no chart borders. The share of gold strokes grows from 10 % at the belt to 54 % at the hem, 16 % on the vest; softer and lighter below the front cloth. The game light adds green and blue, so gold and rose are painted redder than the sprite's (first version was stripes that turned beige and blotchy at LOD1). Linings dark red cloth. Cuffs pale gold with a white light.
Between the tiers the sprites change only hair, shaft and gem (`native_tones.py`). Hair and brows are one region of the head set, painted medium brown and dyed by ramps (`ramps.py`: the sprite's dark, middle and light tone at the 10th, 50th and 90th percentile). Staff: regions shaft and gem.
Eyes: `m460_head_glow.png`, colour and strength under `eye` in `tune.json`. Body and hands take one skin tone; the head's neck line is brought to the body's tone (`compose.py`).

## Texture
UVs: Body 72.7 % of its 2048 square, Head 65.7 % of 1024, staff 31.9 % of 512 (long thin pieces); stretch p90 1.17 / 1.30 / 1.14 after the warp. Density spread 3.1 and 3.5: hidden cloth, soles and skin under the hair get few texels on purpose.
Both eyes share the right eye's piece, mirrored: the packer gave the left one 124 texels (`fix_frozen.py`, once after `uv.py`; it also turns 56 lid triangles near the neck back into skin).
Paint: Codex views on renders of this mesh (`references_repaint/`), projected (`project.py`), merged, graded (`compose.py`, `tune.json`). The image service refused the two side views of the bare chest; they were not asked for again in other words, the flanks and arms come from the front and back views (84 % seen, the rest filled from its neighbours).
The cloth under every stone carries the stone's colour, so a far level may drop the stone. The head's skin tone is set from the visible face, not from the skin under the hair.
The left half of the face reads the right half's chart mirrored (`face.py: mirror_uv`), 2.19 instead of 0.96 texels per mm.
Waxy-skin check (`wax.py`): body sd 25.1, detail 6.74; head sd 23.5, detail 9.78.
LOD2 and LOD3 carry the front cloth as clean strips made from LOD0's own grid (`strips()` in `lods.py`), lifted off the coarse skirt only after the textures are filled, else the texel search finds the wrong strip.
Far levels: head and body collapse apart from each other, so both keep the same points of the neck line (`hold` in `lods.py` and `qem.py`). The staff's shaft only loses sides, never a ring, every piece keeps its ends and the blade stays whole (`staff_lods.py`); before that shaft and blade vanished from a few metres on. Since the reduction `reduce/staff_far.py` replaces these levels by chosen rows and sides of LOD0. LOD3 needs the skirt's lining: without it `see_through.py` counts 208,421 rays instead of about 12,000.

## Donors
| Clip | Trunk, legs and timing | Why |
| --- | --- | --- |
| Attack | robed caster donor, one-handed throw | the left hand throws, the right side stays free for the staff |
| Cast | the Cast of the earlier project (`donor_glb.py`) | the user had accepted this big gesture: both arms high over the head, then down and forward |
| Strike (proposed for melee) | same donor, overhead blow | weight goes into the blow |
| Standing, Walking, Jog, Hit | same donor | calm robed gait, same rig family |
| Fidget | priest donor | a blessing with one hand |
| Death | monk donor | knees first, then onto his front |

Staff and arms follow authored paths on the donors' timing. Names of donors and clips: `work/donor_clips.json`, never in git.

## Clips
| Clip | Seconds | Light or blow | Note |
| --- | --- | --- | --- |
| Standing | 3.00 | | |
| Walking | 0.86 | | stride 1.247 m |
| Jog | 0.60 | | stride 1.80 m |
| Attack | 1.50 | 0.58 | light from the left palm |
| Cast | 2.70 | 1.43 | light from the staff's head, palm open beside it |
| Strike | 1.36 | 0.57 | staff brought down from overhead at the player's chest, arm stretched forward, grip near the middle line; sinks to 1.13 m in front of him after the hit |
| Hit, Fidget | 0.70, 2.70 | | |
| Death, Dead | 2.40, 1.00 | | on his front, staff beside him |

## Gates
`gate.py` (every frame on the mesh), `look_gate.py <yaw> <pitch>`, `holes.py` (see-through places by part), `trace.py` and `traj.py` (attack at the victim), `checks.sh` (plain GLB, both gait gates, check_glb, see_through, look check). `stop_a2.sh` makes the review pictures and the film (`movie.py`).

Result of 25 Dec 2026 on the final build, limits not relaxed:
- `gate.py`: 4 values over, all in Death and hidden inside the robe: hem 19 mm in the floor, skin through the crunched waist 46 mm (15 frames), foot 14 mm outside the skirt's sheet, front cloth 26 mm in the skirt under the body. Skin through the top is clean now in Attack, Cast, Hit and Strike.
- Feet slide 0.0 mm in Standing and Fidget, 1.4 mm in Hit; knees against the planted feet left -4, right +4 degrees.
- `look_gate.py 15 8`: clean but for Strike, hair 5 mm in the collar (limit 4), one frame before the hit.
- `gait_gate.py`: passed. The installed gait gate on the new rows (`gait_rows.py`, scale 104.9): passed, walk played at 1.06 / 1.20 / 1.33 and run at 1.03 / 1.16 / 1.28 times its own speed for A / B / C (limit 1.5), floor ok. `check_glb.py`: no FAIL. GLB against the clips: 0.0 mm.
- `see_through.py`: holes of about 6 million rays: LOD0 580, LOD1 3,664, LOD2 10,138, LOD3 13,489 (before the reduction 528, 1,341, 9,396, 12,872); most at LOD2 and LOD3 are the front strips, one-sided, seen from behind.
- Strike, hit at 0.57 s: hand 0.70 m ahead, 1.23 m high, 8 cm right of the middle; staff 11 degrees off the line to the victim; tip 1.25 m ahead, 1.25 m high, 1 cm off the middle, 14.6 m/s at the hit; elbow 13 cm outside the shoulder joint (target 10), chest turned 43 degrees (target 25 to 35), right wrist 40 degrees at most.
- Cast, light at 1.43 s from the staff's head: tip 1.28 m ahead, 0.19 m to his right, 1.42 m high; staff 25 degrees off, mostly upwards (9 to the side), left palm 30; elbow 12 cm outside (target 10), wrist 39 at most.
- Attack, light at 0.58 s from the left palm: 0.77 m in front, 1.52 m high, palm 36 degrees off.
- Wind-up against the native action (0.50 / 0.625 s): Attack 1.16 / 0.93, Cast 2.86 / 2.29 (the length of the accepted clip), Strike 1.14 / 0.91.
- Game: `stop_b_game.sh`, outdoors, in a dungeon, one picture past each LOD switch, and one fight in the MAW ruleset; no load error.

## Lighter levels (25 Dec 2026)
- Defaults of `lods.py` (`LIGHT`, `LIGHT_KEEP`, `LIGHT0`): what LOD0 itself shows in under 1 % of the pictures (`reduce/seen.py`) is left out of the far levels; the robe of LOD2 and LOD3 is a grid of chosen folds and rows with a closed hem (`robe()`), not a collapse; seldom seen skin is tucked under the cloth (`TUCK`), skirt and top stand out a little (`PUFF`). LOD2 keeps the heavier eyes and collar, LOD3 the heavier eyes and hair, from `work/lod_heavy/`.
- LOD0 is lightened last (`reduce/lod0.py`), so all other levels come from the whole LOD0: only covered cloth, linings, shins and the back of the top lose triangles; face, hair, hands, collar, armholes, front cloth and hem are locked.
- `LOD_NEW=0` gives the heavier levels again. `reduce/build.sh` builds a candidate with other budgets, `reduce/final.sh` proves that the plain build gives the files in `export/`.
- Known flaw, accepted by the lead: a few light dots on a fold in the front view of the Cast at LOD2.

## For the lead: regression case
`mm8_cleric_actor_models_keep_tiers_roles_and_staff_cast`:
- node `Cleric`, sockets `Socket_Staff_Head`, `Socket_LeftPalm`, `Socket_RightPalm`, joints `B_Spine`, `B_Neck`, `B_Head` and `Staff` keep their names; three variants; one attachment on node `Staff`. The case names the attachment file `mm8_m460_staff.glb`; the new one is `mm8_m460_staff_opus.glb`.
- Rows of `actors.yml` (ids 46, 47, 48): scale 104.9, stride_length 1.247, run_stride_length 1.80, walk `Walking`, run `Jog`; attack impact 0.58 from `palm_left`, cast impact 1.43 from `staff_head`; look limits yaw 15, pitch 8 (as today).
- Clip seconds: Standing 3.0, Walking 0.86, Attack 1.5, Cast 2.7, Hit 0.7, Death 2.4, Dead 1.0, Fidget 2.7 (the case has 2.0, 0.8, 2.7, 2.7, 0.6, 2.0, 1.0, 2.4); besides them Jog 0.6 and the new Strike 1.36, bound as `attack_melee`, impact 0.57. No clip of the old model is missing.
- Standing height 187.9 at scale 104.9 (LOD3, which the case measures, 186.6): passes the case's 188 +- 3.
