# Notes for lead H's five workers (26 December 2026)

Characters: `mm8_ratman`, `mm8_m604` (ether knight), `mm7_m254` (golem), `mm8_m612` (gog), `mm8_m520` (cyclops); projects `<model>_opus/` (`<P>`). Your lead is lead H. [waves/RULES.md](waves/RULES.md) has the last word; this page adds what is special about these five.
You are the only worker of one character, from the first look to the finished reduction. You are resumed for every round, but write `<P>/README.md` and `<P>/HANDOFF.md` after every step as if you could not be.

## Read, in this order

All in `opus_wave/` unless a path is given (`..` = `level_generation/creatures/`): `BRIEF.md` (contract), `ASTRA_TIPS.md` (binding), your brief in `../astra_prompts/`, your task `lead_messages/<model>.md`, `BATCH2_NOTES.md` to `BATCH7_NOTES.md` (quality, clips, gates; not the Astra lines, character lists and wrapper names),
`CLAUDE_TOUCHUP.md` ("Animation: attacks first"), `motion_trace/README.md`, `HEAD_BOB.md`, `REVIEW_PANEL.md` (section 2 is what three reviewers will look for), `../PAINT_OVER_TEXTURING.md`, `../ANIM_LIBRARY.md`, `../claude_shared/anim_library/donors/DONORS.md`. Before the reduction: `REDUCTION_BRIEF.md`, `REDUCTION_BATCH4.md`.

## Order of authority

What the user said (task), then the raw bitmaps (`<P>/review/lead_native/*.png`, enlarged by the lead; `raw/` there has cut-out stand frames), then the task, then masters and brief. **Every set of masters here invents things; the task names them.** Magenta on the sheets is the colour that each tier's palette replaces, not a real colour: see `tiers.png`.

## Not a human body by force

MPFB is a start for skin, hands, face and joints where the sprite is close to a human (cyclops, perhaps ether knight and golem); the ratman and the gog's head, hands and feet are sculpted from the sprite. Neck, chest, belly, back and legs are compared with the raw sprite from the side at equal height before STOP A.

## Speed

Short commands. Split slow work (clips, views, parts, levels, tiers) into independent pieces and run them side by side in one call, within the caps; own checks finish in about a minute. Never skip or thin out a check for speed, and never overload the PC. Falls and long clips: film every fourth frame first. A blow: every frame.

## Heavy jobs

`opus_wave/wave_heavy.sh h <cap GB> <command...>`: Blender 6, bake 8 to 12, game 6 with `LOCAL=1` in front. Three at once for all five of us: put a chain of small steps into one script and one call. At most 6 Blender threads. Waiting is normal. Scripts copied from other projects call other wrappers: change those calls.
`opus_wave/leadh_film.sh <model> <body.glb> <out dir> <clips|all> [held.glb node]` films front, three-quarter and side at once (`STEP=1` every 30 Hz frame, `STEP=4` for falls). Reuse one folder, `<P>/work/film/`. The lead writes to `<P>/work/film/lead/`.

## Quality bar in numbers

- LOD0 at most 12,000 triangles, 110 joints, 4 influences. Body atlas 2048, head 1024; median density of the body at least 1,000 px/m; atlas use at least 68 % body and 65 % head; fragments at most 3 %; stretch p90 at most 1.5. 28 painted pictures or more, one view of one part each.
- Limbs and lengths against the **native bitmap** at equal height, front and side: thickness within 10 %, heights of elbow, wrist, fingertips, knee and ankle within 1.5 % of the body height. Table at STOP A.
- At STOP A already: `see_through.py`, both gait gates, `attack_review/energy.py`, `trace.py`, `arm_in_body.py`, `motion_trace/scan.py`, `arm_spin.py`, `toe_drag.py`, `cloth_motion.py` and `robe_wobble.py` where cloth hangs, look limits at every corner. Tools that write into their own folder are copied first.
- Look into every opening (collar, sleeve, trouser leg, boot, mouth, skirt) against a magenta background: lining 6 to 8 cm deep, closed ends.

## Attack: the weakest part of all five today

Films of the installed ones: `<P>/review/lead_old/{front,quarter,side}/`. Common fault: **the arm goes up and stands still for a third of the clip, then the blow happens in two or three frames, then the end pose stands still again.** That is exactly what the user complained about on two of these five.
- Read REVIEW_PANEL.md, section 2 A, and answer its eight points in writing at STOP A.
- Audition at least two donors, better three, on your own body beside the installed clip, filmed side by side from the victim's eyes, from three-quarter and from the side. Donor clip names only in `<P>/work/`.
- No stop longer than two frames between wind-up and blow and none after it. Hips, chest, arm, weapon peak in turn; the weapon or hand runs on past the hit and comes back in one flow. The whole body works: weight shifts from the rear to the front foot, knees stay over planted feet.
- Weapon or hand reaches the victim straight ahead at the hit, face at most 8 degrees off the victim; edge leads; wrist at most 45 degrees; hand 8 cm or more clear of head, horns and chest.
- Report the clip's hit time against the sprite's action time (the engine squeezes the wind-up): ratio above 1.3 is bad.

## Tails (ratman, gog)

Own bone chain, 6 to 9 joints, with a lag from root to tip in every clip; never through legs or floor; lies down on the ground in the death and stays there. Loop start = loop end.

## Paint

Judge colour in the game against `render original_sprites x1`, every tier. Broad light and shadow as on the sprite, not one flat tone; no clay, no plastic, no common speckle. Real metal has a metal map (metallicFactor 1, painted map as in `mm7_m406_astra/scripts/export4.py`) and still has to look gold in the shade and in a dungeon: put the bright and dark bands of the sprite into the colour too.
Tier colour stays exactly on its part: a hard mask, checked at 1:1 along every edge.

## STOP A: pictures in `<P>/review/stopA/`

1. Detailed mesh and game mesh in grey, five views, beside sprite and installed model at equal height. 2. Head from 1 m: front, three-quarter, both profiles, back, from above, beside sprite and masters. 3. Hands and feet close, grip from four sides.
4. Every clip as strips; the blow frame by frame from the victim's eyes, with the traced path of tip and hands from front, side and above. 5. Limb table, gates with numbers, donors with reasons. 6. **What gets better than the installed model, point by point, and what you still see wrong.**

## STOP B: `<P>/review/stopB/`

Painted candidate, not installed: tiers near and far beside the old model and the sprite, head at 1:1, the attack in the game from the victim, walk, run, death, corpse, all gates again on the final GLB. Quick LOD preview only. The game runs from a private hard-linked copy that is deleted afterwards.
After it: panel of three, fixes, recheck, and only then LOD1 to LOD3 and shadow meshes.

Report at most 30 lines, your own worst points first, absolute picture paths. End your turn at each stop. Nothing into `assets_dev` or `assets_source`, not even for a test; no git writes; no other project; no shared file; no further agents; no deletes except your own files by absolute path. Project at most 2.5 GB. Meshy only as a fallback, at most 60 credits, through `tools/creature_meshy.py`. Codex only for pictures, through `claude_shared/codex_slot.sh`.

## Found on the way

- `claude_shared/look_check.py` (line 37) hides every mesh with "lod" in its name, so a body called `..._LOD0` is never tested. Use a copy in your own scripts that hides only LOD1 and up, shadow and caster meshes. (Gog worker, 26 December; the shared file is unchanged.)

## Review panel of these five

**All three reviewers of lead H's five are Astra (`gpt-6.3-astra`, xhigh), not two Opus and one Astra (user, 27 December 2026).** Started together with `opus_wave/leadh_review.sh <model> <round>` as one background command: `astra1` goes deepest into D, `astra2` into C, `astra3` into E; the same three sessions are resumed for a recheck. Workers and fixes stay Claude. The rest of REVIEW_PANEL.md is unchanged.

**Look and held weapon (2026-12-28, found by the panel on the ratman):** test the head turn over the whole range, not only at its limits: yaw in steps of 5°, pitch at least at both limits, half way and 0, in every clip the look plays with. The snout went through the blade at 15 to 25° and was free at 0° and 35°.

## Ether knight, my own open point beside panel 2 (28 Dec)
- Gold of the knee guards, game by day at 2 m: mean 186,141,82, red to blue 2.56; sprite 172,143,102 and 1.7; panel 1 had 151,132,95 and 1.64. Wanted: about 2.0, brightness as now, cream lights on the raised parts.
- Mantle hem on the free arm 54/43/58 mm a frame at Attack f24-26 (limit was 35): it follows the fast arm; judge by the panel's eye.

## The user's feedback, 28 Dec
Ratman and ether knight: attack without energy, may be faster. Gog: the installed one is better to look at (face, scale texture). Cyclops: too dark. Orders in `lead_messages/`. Measure attacks with `leadh_energy.py` BEFORE showing them (accepted: hand 5.7 to 6.9 body heights a second, hit at .40 to .60 s, pelvis 20 to 30 %).
The gog's walk as run is the user's own old order: not a question any more.

**The user on the new attack of the ether knight, 28 Dec: "good".** The clip is fixed now: the panel may only ask for repairs of plain faults in it, no change of kind, times or force.

**The user on the new attack of the ratman, 28 Dec: "ratman ok aswell".** The clip is fixed now. No word yet about installing.

**The user on the golem, 28 Dec: "golem good".** Accepted; no word yet about installing.

**The user on the new skin and face of the gog, 28 Dec: "fine now I guess".** Accepted, but lukewarm: finish with the softened lines and show the final picture beside the installed one again.

**28 Dec, waits for the user:** golem gold G3 (`mm7_m254_opus/work/colour/G3.glb`), ether knight trial head (`mm8_m604_opus/work/face_trial/mm8_m604.glb`, LOD0 12,027: 27 over the limit, far levels and head-turn gates still to do), gog against the installed one, cyclops not commented. Golem project 2,758 MB: trim after the pick.

28 Dec, user: "golem G3 OK, ethernknight OK, cyclopse - OK, gog - still looks to me like a lot of the dark splotches idk?" -> golem G3 and the ether knight's trial head go into ready/; cyclops accepted; gog: cause and two trials (lead_messages/mm8_m612.md, last section). Nothing to be installed without the user's word.

28 Dec 14:15: all five finished; done_h.md written. Next only on the user's word: install (and commit). Gog's final skin not yet judged by the user; if rejected, the installed gog stays.
