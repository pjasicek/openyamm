# mm8_m488 (MM8 minotaur villager): handoff, paused 28 December 2026 on the user's word

Worker of lead J, first of the four minotaurs, on the way to STOP A. **State: only reading and looking is done. No script, mesh, rig, clip or gate
exists; nothing was measured with a tool; no job is running; no file outside this one was written.** `review/` holds only the lead's pictures.
Paths are relative to `level_generation/creatures/` (`<P>` = `mm8_m488_opus`).

## Read
- Fully: `opus_wave/LEADJ_NOTES.md` (binding), `opus_wave/lead_messages/mm8_m488.md` (task, wins over brief and masters), `astra_prompts/mm8/D04_mm8_m488.md`,
  `waves/RULES.md`, `BRIEF.md`, `ASTRA_TIPS.md`, `BATCH2` to `BATCH7_NOTES.md`, `LEADG_NOTES.md`, `CLAUDE_TOUCHUP.md`, `REVIEW_PANEL.md`, `HEAD_BOB.md`, `motion_trace/README.md`,
  `PAINT_OVER_TEXTURING.md`, `ANIM_LIBRARY.md`, `ALL_dark_paint.md`, donor note `claude_shared/anim_library/donors/lomm/TROLL.yml`.
- Partly: `DONORS.md` (only the rows for troll, orc, lizard, golem, goat, cow and similar), `mm8_ratman_opus/scripts/clips.py` (lines 1 to 233 of 351).
- Not yet: donor notes `ELEMENTALEARTH.yml` and `LIZARDWARRIOR.yml`, the body of the regression case (`game/outdoor/HeadlessOutdoorDiagnostics.cpp`, from line 10782; numbers for the README),
  the reduction briefs (needed only later), `clay_glb.py`, `gates.py`, `grip.py`, `stopa.py` of the ratman (output was cut off).

## Looked at (full size)
All sheets in `<P>/review/lead_native/` except the single files in `raw/`; `lead_old/` front Attack, side Attack, side Walking, quarter Jog; `ingame/before/01-close.png`; masters
`mm8_m488_claude/references_hd/{01_front,02_back}.png` and `references_head/01_front.png`. Not opened: the other films and game pictures, `ingame/before_fight/`.

What I saw, by eye (to be measured):
- Side view: back rises from the kilt into a round hump, the head hangs in front of it, muzzle well ahead of the chest, forehead only a little above the hump. Arms hang to about mid kilt, loose fists.
- Stand: hooves wide apart, knees bent, one leg ahead (`m488sa2`). The knee sits just below the hem. The sprite's hock is only a slight kink at the black band; the lead's notes ask for a clear hock pointing back.
- Kilt: upper edge rolled over and standing off the belly, lowest at the front; rope wound about three times with a small knot at the front; hem with corners lower than the middle, seam at his right front; in the walk the raised thigh pushes it forward.
- The walk sheets show arms swinging bent across the belly, trunk leaning forward and turning.
- Attack: `aa`, `ab` left arm forward at face height, right fist at the hip, chest turned to his right; `ac` straight right punch at muzzle height, trunk leaning in; `ad` the fist hooks over; `ae` recovery. The sprite's legs hardly move, so step and hip drive are ours.
- Hit: `na` to `nd` head thrown back, arms open, then `ne` doubled over. Fidget: `fa`, `fb` bow with bent arms, `fd` to `ff` head straight up, hands spread. Death: `da` reels back, `db`, `dc` on his back and side with arm and hoof in the air, `xa` on his side. So the hands need both a fist and a spread pose.
- Dewlap: a sharp pale fold from chin to chest in `nc0`, `nd0`, `fd0` to `ff0`, brown patch in the side views.
- Tiers: palettes 489 green, 490 purple, 491 dusty red change the kilt only; its shade side is teal, dark purple, dark violet (shade, not a region).
- Installed model: legs do not move at all in Attack, the left hand strikes, it stands in the end pose for many frames; chin up; open clawed hands; bands on both wrists.

## Known numbers (from files, not measured by me)
- Installed: 6,639 triangles, 108 joints, standing height 206.4 game units / scale 97.8354 = 2.11 m; rows for ids 67 to 69 in `assets_dev/worlds/mm8/models/actors.yml` from line 6277:
  Walking 2.1503 m, Jog 3.5602 m, Sprint 4.9617 m, impact 1.0 s for both attacks, look 20/12 on `B_Neck` and `B_Head`, `upper_body_root: B_Spine`, sockets on `B_L_Hand` and `B_R_Hand`.
- Clip seconds: Standing 2, Walking 1, Attack 1.9, Hit .5, Death 1.5, Dead 1, Fidget 3.9, Jog .74, Sprint .6.
- Troll clip Hattack2 (both arms) has its contact at .41 s, Hattack1 (left claw) at .38 s; the troll's run and deaths need floor work.
- Disk 84 GB free at the start of the work.

## Plan (my choice, nothing of it is tried)
1. Copy the numpy kit of `mm8_ratman_opus/scripts/` into `<P>/scripts/` and change paths and wrapper letter (h to j): `sdf.py` (distance fields, surface nets), `nb.py` + `rays.c` (rays, subdivision, thinning, parts),
   `shot.py` (clay pictures without Blender), `motion.py` (rig, donor retargeting, IK, skinning), `plant.py` (footprints), `donor.py` (donor clips from the GLBs; keys in `work/donors.txt`), `cloth_in.py`/`cloth_sim.py`/`garment.py` (kilt), `rig.py`, `skin_low.py`, `clay_glb.py`, `check.sh`.
   The ratman is the nearest finished pattern: hump, hanging animal head with a jaw joint, own body from distance fields.
2. Trunk, arms and hands: MPFB body posed into his stoop (pattern: `mm8_m520_opus/scripts/{dump_body.sh,dump_body.py,body.py,macro.json}`), read as a distance field and joined to own fields for bull neck, hump, head and legs, so that muscles and hands are real and the skin is one closed surface. Untested idea; fall back to pure fields as on the ratman.
3. Scripts for the other three minotaurs, each with parameters on top and a docstring: `bullhead.py` (skull, eyes, muzzle, ears, horns, mouth, dewlap), `hoofleg.py` (thigh, shank, cannon, hoof with two toes and dew claws), `legsolve.py` (hoof path + hip + knee direction -> four joints, knee forward, hock back).
   `plant.py` knows only thigh, calf, foot, toe, so its IK must be replaced by `legsolve.py`.
4. Attack: audition troll, earth elemental and fist clips of the RPG set on the own body beside the installed clip; hit at .40 to .60 s; measure the sprite's action time.

## Exact next step
Measure the sprite: `review/lead_native/raw/m488sa0_a.png` (front) and `m488sa2_a.png` (side), 256 px each: heights of horn root, eye, muzzle, hump, shoulder, elbow, wrist, belt, hem, knee, hock, fetlock, widths of all limbs, place and distance of the hooves,
scaled to 2.11 m. Write them as `scripts/joints.py` and as the limb table for STOP A. Then step 1 of the plan. `README.md` does not exist yet: write it with the first script.
