# mm6_min1 (MM6 minotaur with axe): hand-off, 2026-12-28, paused on the user's word

**State: before STOP 0.** Reading is mostly done, the measuring tool exists. No limb table, no axe, no rig, no audition yet. Nothing was modelled, rendered in Blender, installed or committed; no jobs are running.
Task: `../opus_wave/lead_messages/mm6_min1.md` (what STOP 0 must deliver). Rules: `../opus_wave/LEADJ_NOTES.md`. Brief: `../astra_prompts/mm6/D05_mm6_min1.md` (wrong about legs and hooves).

## Read
- Fully: LEADJ_NOTES, task, brief, waves/RULES, BRIEF, REVIEW_PANEL, CLAUDE_TOUCHUP, BATCH2 to BATCH7, HEAD_BOB, motion_trace/README, ANIM_LIBRARY, LEADG_NOTES, ALL_dark_paint, ASTRA_TIPS (very long lines were cut at 900 characters). LEADI_NOTES: most of it.
- DONORS.md: only the rows that name axe, orc, ogre, giant, warrior or two-handed.
- **Not read yet:** `../PAINT_OVER_TEXTURING.md`, `../opus_wave/REDUCTION_BRIEF.md`, `REDUCTION_BATCH4.md` (not needed for STOP 0).
- Seen at full size: all 11 sheets in `review/lead_native/`. Of `review/lead_old/`: Attack from front, side and quarter, Walking from quarter. Not opened: Run2, the `cell*.png`, `review/ingame/`, the HD masters, the head beside the installed head.

## Measured
- Native sprites `../mm6_min1/native/*.png`, 304 x 285, sole line about y = 284. Heights including horns: front `min1fia0` 262 px, side `min1wkc2` 267, back `min1wkc4` 266. `min1sta` (the stand) uses the `wkc` frames in all five views.
- Sprite scale .7 units per px for A, .8 for B (C not looked up). So 266 px = 186 units = 1.85 m at model scale 100.92.
- Installed `assets_source/worlds/mm6/models/mm6_min1.glb` (Y up, faces +Z, his left at +X), first Standing frame, height in m: pelvis 1.057, chest `B_Spine2` 1.423, neck 1.513, head joint 1.587, upper arms L 1.467 / R 1.403, right hand 1.204, left hand 1.164, knees about .57, ankles about .21.
- Bones `B_*`, full fingers, upper-arm and forearm twists. `Axe` is a child of `B_R_Hand`, `Socket_Axe_Head` a child of `Axe`. Four skirt joints (F, B, L, R) under each of pelvis, spine, spine1, both thighs and the right calf. Every clip keys 246 channels.
- Installed axe `mm6_min1_axe.glb`: node `Axe`; haft along Y from .142 (butt) to 1.338 (tip), blades along X to +-.306, thickness Z +-.048; 828 / 389 / 343 / 127 triangles; metallicFactor 1 with map; three variants. The right-hand fingers grip at (-.026, .713, .006) in axe space in every clip (`../mm6_min1_reduce_claude/README.md`).
- Binding: see the task, point 11; confirmed in `assets_dev/worlds/mm6/models/actors.yml`, lines 4045 to 4154. A search for "minotaur" in `sprite_attack_timing.yml` found nothing, so the sprite's action time is still open.

## Seen
- Sprite attack: `ata0` axe upright over the right shoulder, chest turned to his right; `atb0` axe swung out to his right, left foot lifted; `atc0` axe in front of the chest, blade edge-on to the viewer, left foot down; `atd0` through to his left; `ate0` coming back. The hands move along the haft: in `atb0` the left one is close to the pommel.
- Installed attack: feet stay in their places; in the wind-up both forearms cross in front of the face and the haft lies over the head at horn height; the blow ends low at his left knee (a chop down to the left, not the sprite's cut at chest height); the left elbow then stands out high with a sharply bent wrist.
- Installed head: long narrow snout, small horns. Sprite horns reach far forward, about to the nose ring in profile, so they matter for the wind-up; the installed body lacks them.
- Sprite details: loincloth longer and darker behind; mane ends in a point between the shoulder blades; the collar rises from the throat to the nape; in `dea0`/`deb0` the left hand is open and off the haft, the right holds on.

## Decided (my choices, open to change)
- Clip solver in plain numpy with the rig as input, so that it can be used again on the new body: trunk and hips from the donor, feet planted by leg IK, **axe path first, both arms solved to the haft**, donor wrists never copied.
- Proxy = installed body plus simple horns and muzzle of the sprite's size on `B_Head`, for clearance.
- Candidates: `work/donors.md` (names stay out of tracked files). Expected to be the most useful: a horizontal two-handed cut, because the sprite's blow is one. Untested.

## Scripts
- `scripts/grid.py <out.png> <zoom> <sprite[:x0:y0:x1:y1]> ...`: native bitmaps enlarged with a pixel ruler, y counted up from the sole line. Made and not yet opened: `work/tmp/g1.png` (fia0), `g2.png` (wkc2), `g3.png` (wkc4), `g4.png` (wke1), all 7x.
- `scripts/info.py`: prints clips, joint tree with positions, axe bounds of the installed files (run with `../claude_shared/gltf_venv/bin/python`). Imports the read-only `../mm6_mfp_opus/scripts/fk.py` (GLB reader and forward kinematics).
- To copy from: `../mm8_m432_opus/scripts/audition.py` (stick figures of donors from npz), `../mm8_m456_opus/scripts/{blow,plant,clips}.py`. Not read beyond the first one.

## Next step
1. Open `work/tmp/g1.png` to `g4.png`, read off widths and landmark heights, write the limb table with targets (px, % of height, m) here and as a picture in `review/stop0/`.
2. Axe as a finished grey model in the same frame and node as today's: double crescent, engraved panels in relief, blue gem, spear point, wrapped haft, ferrules, pommel.
3. Dump the donors to npz in one Blender job, audition at least three on the proxy beside the installed clip (victim's eyes, three-quarter, side), measure with a copy of `../opus_wave/leadh_energy.py`.
4. Rig plan, README.md (not written yet), pictures in `review/stop0/`, report of STOP 0 (at most 25 lines). No body modelling before the lead passes on the results of `mm8_m488`.
