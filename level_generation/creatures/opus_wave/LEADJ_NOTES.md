# Notes for lead J's five workers (28 December 2026)

Characters: `mm8_m488` (cow villager), `mm6_min1`, `mm7_m286`, `mm8_m484` (three axe minotaurs), `mm8_m576` (triton); projects `<model>_opus/` (`<P>`). Your lead is lead J. [waves/RULES.md](waves/RULES.md) has the last word; this page adds what is special about these five.
You are the only worker of one character, from the first look to the finished reduction. You are resumed for every round, but write `<P>/README.md` and `<P>/HANDOFF.md` after every step as if you could not be.

## Read, in this order

All in `opus_wave/` unless a path is given (`..` = `level_generation/creatures/`): `BRIEF.md` (contract), `ASTRA_TIPS.md` (binding), your brief in `../astra_prompts/`, your task `lead_messages/<model>.md`, `BATCH2_NOTES.md` to `BATCH7_NOTES.md` (quality, clips, gates; not the Astra lines, character lists and wrapper names),
`CLAUDE_TOUCHUP.md` ("Animation: attacks first"), `motion_trace/README.md`, `HEAD_BOB.md`, `REVIEW_PANEL.md` (section 2 is what the reviewers will look for), `../PAINT_OVER_TEXTURING.md`, `../ANIM_LIBRARY.md`, `../claude_shared/anim_library/donors/DONORS.md`, `lead_messages/ALL_dark_paint.md`,
the "What the first / second review panel found" parts of `LEADG_NOTES.md`. Before the reduction: `REDUCTION_BRIEF.md`, `REDUCTION_BATCH4.md`.

## Order of authority

What the user said (task), then the raw bitmaps (`<P>/review/lead_native/*.png`, enlarged by the lead; `raw/` there has cut-out stand frames), then the task, then masters and brief. **Every set of masters here invents things; the task names them.** Bright green on `stand.png` of the MM7/MM8 minotaurs is the colour that each tier's palette replaces: see `tiers.png`.

## The four minotaurs are four characters

Share scripts, rig ideas, UV and paint recipes and donors, never a mesh, face or paint. In the line-up each is known at once from its own sprite:
| | Horns | Skin | Legs | Wears |
|---|---|---|---|---|
| m488 | short, tan, out and up | white with black patches | hoof, hock | rough kilt, rope, no weapon |
| min1 | black-grey, out, forward, thin tips up | dark brown fur, pale bare legs | **human legs, shoes, lattice greaves** | gold bands with gems, fur loincloth, two-handed axe |
| m286 | huge lyre, ivory, red tips | grey-brown skin, brown shaggy legs | hoof, hock | jewelled belt, spiked bracers, ragged kilt, axe in one hand |
| m484 | huge lyre, ivory, red tips | red-brown | hoof, hock, slimmer | studded harness, steel bracers, mail kilt, axe |

`mm8_m488` goes to STOP A first; what its review finds goes to the others before they model their bodies.

**Bull head.** A real bull's skull under the skin: broad flat forehead, long nasal bone, cheek bone, jaw muscle, eyes set at the SIDES under a heavy brow, wide muzzle with comma-shaped nostrils that have depth, wet nose pad with fine cells, a split below the nose, lips, a lower lip shorter than the upper. Ears are bowls on a stalk below the horn, with fur and a paler inside.
Horns grow out of a collar of skin and hair, are oval at the root, ringed near it and smooth at the tip. Set the new head beside the installed one and beside the sprite at 1 m, front, three-quarter, profile, before you go on.

**Neck and trunk.** A bull's neck is as wide as his head and runs from the back of the skull into a hump over the shoulder blades; the head hangs forward of the chest. This is where a man with a bull mask gives himself away. MPFB may be the start for skin topology, hands and muscles; compare neck, chest, belly, back and legs with the raw sprite from the side at equal height.

**Hoofed legs (m488, m286, m484).** Thigh, knee (bends forward), shank, **hock (points backward)**, cannon bone, fetlock, cloven hoof: two toes with a real gap, flat on the ground, dew claws behind. Rig: thigh, shank, cannon, hoof, each a joint of its own. In every frame of every clip the knee points forward and the hock backward; the planted hoof lies flat and does not slide.
Human donors have no hock: solve the leg from the donor's ankle path (hoof position), hip height and knee direction, do not copy its rotations. `lomm/LIZARDWARRIOR` and the installed clips have real bent legs.

**Fur** is painted (and lightly modelled at the silhouette) in tufts that follow the body: long on mane, thigh backs, knees and fetlocks, short and smooth on trunk, arms and face. Never gravel, never one common speckle. Large muscle forms first; the user on m286: "minotaurs muscles need to stand out more ... chest, abs, arms".

## Speed

Short commands. Split slow work (clips, views, parts, levels, tiers) into independent pieces and run them side by side in one call, within the caps; own checks finish in about a minute. Never skip or thin out a check for speed, and never overload the PC. Falls and long clips: film every fourth frame first. A blow: every frame.

## Heavy jobs

`opus_wave/wave_heavy.sh j <cap GB> <command...>`: Blender 6, bake 8 to 12, game 6 with `LOCAL=1` in front. Three at once for all five of us: put a chain of small steps into one script and one call. At most 6 Blender threads. Waiting is normal. Scripts copied from other projects call other wrappers: change those calls. It passes no environment variables on: `wave_heavy.sh j 8 env NAME=value ...`.
`opus_wave/leadj_film.sh <model> <body.glb> <out dir> <clips|all> [held.glb node]` films front, three-quarter and side at once (`STEP=1` every 30 Hz frame, `STEP=4` for falls); `leadj_stills.sh` makes large stills. Reuse one folder, `<P>/work/film/`; the lead writes to `<P>/work/film/lead/`. **Blender comes from snap: anything written to /tmp is gone.**
Never kill a process you did not start; check with `ps -o pid,ppid,cmd -p <pid>` and kill only that exact PID.

## Quality bar in numbers

- LOD0 at most 12,000 triangles, 110 joints, 4 influences. Body atlas 2048, head 1024; median density of the body at least 1,000 px/m; atlas use at least 68 % body and 65 % head; fragments at most 3 %; stretch p90 at most 1.5. 28 painted pictures or more, one view of one part each.
- Limbs and lengths against the **native bitmap** at equal height, front and side: thickness within 10 %, landmark heights (horn root, eye, shoulder, elbow, wrist, belt, hem, knee, hock, fetlock) within 1.5 % of the body height, and the stance: distance of the feet, bend of knee and hock, lean of the trunk, height of the head. Table at STOP A.
- At STOP A already: `see_through.py`, both gait gates, `attack_review/{energy,trace,arm_in_body}.py`, `leadh_energy.py`, `motion_trace/{scan,arm_spin,toe_drag}.py`, `cloth_motion.py` and `robe_wobble.py` where cloth hangs, `leadg_flips.py <glb> 60`, `leadg_loops.py`. Tools that write into their own folder are copied first.
- Look limits: the whole range, yaw in steps of 5°, pitch at both limits, half way and 0, in every clip the look plays with, with the weapon in the hand. Horns and snout against axe, shoulders and spikes. `claude_shared/look_check.py` hides every mesh with "lod" in its name: use a copy in your scripts that hides only LOD1 and up, shadow and caster.
- Look into every opening (kilt from below, bracer, mouth, nostrils, ears) against a magenta background: lining 6 to 8 cm deep, closed ends. The game culls back faces: hems, plates and fins need an underside of their own.
- Look between the keys (quarter steps) as well: the game interpolates.

## Attack: the weakest part of all five today

Films of the installed ones: `<P>/review/lead_old/{front,quarter,side}/`. Common faults: **the legs stand like posts while the arm works; the wind-up or the end pose stands still for a quarter of the clip.** The user's words about the last batches: "attack without energy".
- Read REVIEW_PANEL.md, section 2 A, and answer its eight points in writing at STOP A.
- Audition at least two donors, better three, on your own body beside the installed clip, filmed side by side from the victim's eyes, from three-quarter and from the side. Donor clip names only in `<P>/work/`.
- Real wind-up behind shoulder or head. No stop longer than two frames, neither before nor after the blow. Hips, chest, upper arm, hand, weapon peak in turn; weight goes from the rear to the front hoof and the front foot steps or presses; the weapon runs on past the hit and comes back in one flow.
- The weapon reaches the victim straight ahead at the hit, edge leading, face at most 8° off the victim. Wrist at most 45°; roll of the weapon at most about 15° a frame outside the blow; hand 8 cm or more clear of head, **horns** and chest, the blade too.
- **Measure before you show** (`leadh_energy.py`): the attacks the user liked have a hand speed of 5.7 to 6.9 body heights a second, the hit at .40 to .60 s and 20 to 30 % of the way from the pelvis. A heavy two-handed axe may hit a little later if the task says so.
- Report the clip's hit time against the sprite's action time (the engine squeezes the wind-up): a ratio above 1.3 is bad.

## Cloth

Kilts hang from under the belt, have thickness, folds and an uneven hem, and move with the thighs. Count for every frame of every clip the cloth vertices outside the belt that should cover them, and thigh vertices outside the kilt; the raised-knee poses (run, attack step, death) are where it breaks. From behind too.

## Paint

Judge colour in the game against `render original_sprites x1`, every tier, by day and in a dungeon. Broad light and shadow as on the sprite, not one flat tone; no clay, plastic, rubber or cobblestones. **No pitch-black linings, nostrils or mouths** (`ALL_dark_paint.md`): deepest point 28 to 40 in the brightest channel, most of a lining 45 to 65; measure with `leadg_dark.py`. Black fur is a dark grey with sheen, not a hole.
Shade colours of the sprite are not regions. Real metal has a metal map (metallicFactor 1, painted map as in `mm7_m406_astra/scripts/export4.py`) and must still look like gold or steel in the shade: put the bright and dark bands of the sprite into the colour too. Glowing eyes: also in exact profile and in the dungeon.
Tier colour stays exactly on its part: a hard mask, checked at 1:1 along every edge. Test the direction of the normal map with a lamp from two sides.

## STOP A: pictures in `<P>/review/stopA/`

1. Detailed mesh and game mesh in grey, five views, beside sprite and installed model at equal height. 2. Head from 1 m: front, three-quarter, both profiles, back, from above, beside sprite, masters and installed head. 3. Hands and hooves (feet) close, grip from four sides.
4. Every clip as strips; the blow frame by frame from the victim's eyes, with the traced path of tip and hands from front, side and above. 5. Limb table, gates with numbers, donors with reasons. 6. **What gets better than the installed model, point by point, and what you still see wrong.**

## STOP B: `<P>/review/stopB/`

Painted candidate, not installed: tiers near and far beside the old model and the sprite, head at 1:1, the attack in the game from the victim, walk, run, death, corpse, all gates again on the final GLB. Quick LOD preview only. The game runs from a private hard-linked copy (`mm6_natm_opus/scripts/private_game.sh` is the pattern) that is deleted afterwards; VSync on, minimized, `SDL_AUDIODRIVER=dummy`, HUD off in the pictures.
After it: review panel, fixes, recheck, and only then LOD1 to LOD3 and shadow meshes.

## Always

Report at most 30 lines, your own worst points first, absolute picture paths. End your turn at each stop. **Nothing into `assets_dev` or `assets_source`, not even for a test** (this overrides your brief); `assets_dev` files are hard links, never open one for writing. No git writes; no other project; no shared file; no further agents; no deletes except your own files by literal absolute path.
Project at most 2.5 GB when finished; check `df -h /home` before heavy work, below 25 GB free stop and tell the lead. Meshy only as a fallback, at most 60 credits, through `tools/creature_meshy.py`. Codex only for pictures, through `claude_shared/codex_slot.sh`. No C++ or Vulkan builds. Regression cases that need new numbers: write them into `<P>/README.md`, "For the lead: regression case".

## Found on the way

(The lead adds here.)
