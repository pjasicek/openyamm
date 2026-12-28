# Notes for lead I's five workers (28 December 2026)

Characters: `mm6_ogr` (ogre), `mm8_m540` (ogre mage), `mm8_m436` (ogre villager), `mm8_m480` (troll peasant, also the MM7 troll `mm7_m461`), `mm8_m476` (troll warrior); projects `<model>_opus/` (`<P>`). Your lead is lead I. [waves/RULES.md](waves/RULES.md) has the last word; this page adds what is special about these five.
You are the only worker of one character, from the first look to the finished reduction. You are resumed for every round, but write `<P>/README.md` and `<P>/HANDOFF.md` after every step as if you could not be.

## Read, in this order

All in `opus_wave/` unless a path is given (`..` = `level_generation/creatures/`): `waves/RULES.md`, `BRIEF.md` (contract), `ASTRA_TIPS.md` (binding), your brief in `../astra_prompts/`, your task `lead_messages/<model>.md`, `ASTRA_FIXES.md` (ten faults that came back on nearly every model), `BATCH2_NOTES.md` to `BATCH7_NOTES.md` (quality, clips, gates; not the Astra lines, character lists and wrapper names),
`CLAUDE_TOUCHUP.md` ("Animation: attacks first"), `motion_trace/README.md`, `HEAD_BOB.md`, `REVIEW_PANEL.md` (section 2 is what three reviewers will look for), `../PAINT_OVER_TEXTURING.md`, `../ANIM_LIBRARY.md`, `../claude_shared/anim_library/donors/DONORS.md`, `lead_messages/ALL_dark_paint.md` (before painting). Before the reduction: `REDUCTION_BRIEF.md`, `REDUCTION_BATCH4.md`.
Then `lead_messages/mm8_m440.md` and `../mm8_m440_astra/CLAUDE_FIXES.md` (headings and the entries that concern you): the ogre warrior, the relative of yours whose faults the user marked. Learn from it, do not copy its mesh.

## Order of authority

What the user said (task), then the raw bitmaps (`<P>/review/lead_native/*.png`, enlarged by the lead; `raw/` has cut-out stand frames), then the task, then masters and brief. **Every set of masters here invents things; the task names them.** Loud green, blue or magenta on the sheets is the colour that each tier's palette replaces: see `tiers.png` for the real ones.

## What the user said about work like this (binding)

- "I really want quality": the new one must beat the installed one **at first glance** and close up. If one part of the installed model is better, it is not finished.
- Ogre warrior: the hump swallowed neck and helmet rim, the chest stood out like a shelf, the belt stood off the back like a box. **Neck free all round, throat to belt one deep line, belts lie on the body, seen from the side.**
- Attacks "without energy" were sent back twice. Section Attack below.
- Heads: "The installed one looks better" was said about a gog whose face and skin were softer than the old one. **Set your head beside the installed head at 1 m, same light, before STOP A and again before STOP B.** Never below it in form or in detail.
- "overall shadings are too saturated, like pitch black there?": no black holes, no black linings. "too dark" (cyclops). "a lot of the dark splotches" (gog): blotches on skin stay soft, small in contrast, never like stains. The dark pixels on a sprite are its shadow side, not dark regions.
- "no tier colour on skin". Every edge at 1:1, in every tier.
- "feet not on ground but angled" (your troll warrior): soles flat in every standing pose.
- Skull ornaments are real skulls, with sockets, nose hole, cheekbones and teeth.

## Not a human body by force

MPFB is a start for skin, hands, feet, face and joints where the sprite is near a human (ogre mage, ogre villager, MM6 ogre). Trolls: long arms, narrow sloping shoulders, short thighs, big hands and feet, head carried in front. Neck, chest, belly, back and legs are compared with the raw sprite **from the side** at equal height before STOP A.
**Heavy bodies:** the weight stands on the feet: pelvis over the standing foot, a give in the knee at each landing, belly and chest settle a frame or two later. Belly, arms, forearm gear and thighs never go through each other in any clip: print the depth over all clips.

## Families: who goes first

Ogres: `mm6_ogr` first. Trolls: `mm8_m480` first. The other three do everything except the body's shape in the meantime: study, limb table of the sprite, HD masters, donor auditions, rig, held weapon, gear parts, material briefs. When the lead passes on the first one's findings, go on with the body at once. No mesh is copied between projects; methods, scripts (copied into your `scripts/`) and lessons are.

## Speed

Short commands. Split slow work (clips, views, parts, levels, tiers) into independent pieces and run them side by side in one call, within the caps; own checks finish in about a minute. Never skip or thin out a check for speed, and never overload the PC. Falls and long clips: film every fourth frame first. A blow: every frame.
The user found other leads too slow. Do not polish small spots in many rounds: collect, fix in one go, go on.

## Heavy jobs

`opus_wave/wave_heavy.sh i <cap GB> <command...>`: Blender 6, bake 8 to 12, game 6 with `LOCAL=1` in front. Three at once for all five of us: put a chain of small steps into one script and one call. At most 6 Blender threads. Waiting is normal. **It does not pass on environment variables:** write `wave_heavy.sh i 8 env NAME=value ...`. Scripts copied from other projects call other wrappers: change those calls. Never run a script that lies in another project.
`opus_wave/leadi_film.sh <model> <body.glb> <out dir> <clips|all> [held.glb node]` films front, three-quarter and side at once (`env STEP=1` every 30 Hz frame, `STEP=4` for falls). Reuse one folder, `<P>/work/film/`. The lead writes to `<P>/work/film/lead/`.

## Quality bar in numbers

- Detailed mesh at least 50,000 points with muscles, folds, veins, scars in it. LOD0 at most 12,000 triangles, 110 joints, 4 influences. Body atlas 2048, head 1024; median density of the body at least 1,000 px/m; atlas use at least 68 % body and 65 % head; fragments at most 3 %; stretch p90 at most 1.5. 28 painted pictures or more, one view of one part each.
- Limbs and lengths against the **native bitmap** at equal height, front and side: thickness within 10 % at 16 to 20 places, heights of elbow, wrist, fingertips, knee and ankle within 1.5 % of the body height. Table at STOP A.
- At STOP A already: `see_through.py`, both gait gates, `attack_review/energy.py`, `trace.py`, `arm_in_body.py`, `leadi_energy.py`, `leadg_flips.py`, `leadg_loops.py`, `motion_trace/scan.py`, `arm_spin.py`, `toe_drag.py`, `cloth_motion.py`; look: the whole range, yaw in steps of 5 degrees, pitch at both limits, half way and 0, in every clip it plays with, held weapon and horns included.
- Tools that write into their own folder are copied first. `claude_shared/look_check.py` hides every mesh with "lod" in its name: use a copy that hides only LOD1 and up, shadow and caster meshes.
- Look into every opening (collar, sleeve, trouser leg, boot, mouth, skirt) against a magenta background: lining 6 to 8 cm deep, closed ends.

## Attack

Films of the installed ones: `<P>/review/lead_old/{front,quarter,side}/`.
- Read REVIEW_PANEL.md, section 2 A, and answer its eight points in writing at STOP A.
- Audition at least two donors, better three, on your own body beside the installed clip, filmed side by side from the victim's eyes, from three-quarter and from the side. Donor order: MM9 and Legends of Might and Magic (TROLL, ORC, TITAN, TITANGRAND first), local set, Mixamo, by hand. Clip names of donors only in `<P>/work/`.
- **Energy, measured before you show it:** `../claude_shared/gltf_venv/bin/python leadi_energy.py name=file.glb`. Accepted by the user: weapon hand 5.7 to 6.9 body heights a second, hit at .40 to .60 s, pelvis travels 20 to 30 %. Rejected: 4.0 to 5.1 with the hit at .8 to .98 s. A heavy ogre may hit at up to about .7 s, not later, unless your task says so.
- No stop longer than two frames between wind-up and blow and none after it. Wind-up behind the shoulder or head. Hips, chest, arm, weapon peak in turn; the weapon runs on past the hit and comes back in one flow. Weight shifts from the rear to the front foot, knees stay over planted feet.
- Weapon reaches the victim **straight ahead** at the hit, face at most 8 degrees off the victim; edge leads; wrist at most 45 degrees (sideways about 25); hand 8 cm or more clear of head, horns and chest. The upper arm turns at most 30 degrees a frame.
- Hit time against the sprite's action time (the engine squeezes the wind-up): ratio above 1.3 is bad.

## Paint

Judge colour in the game against `render original_sprites x1`, every tier, by day and in a dungeon. Broad light and shadow as on the sprite, not one flat tone; no clay, no plastic, no common speckle over skin, metal and leather. Real metal has a metal map (metallicFactor 1, painted map as in `mm7_m406_astra/scripts/export4.py`) and still has to look like metal in the shade: put the bright and dark bands into the colour too.
Holes and linings: `ALL_dark_paint.md`, checked with `leadg_dark.py`: deepest 28 to 40 in the brightest channel, linings 45 to 65; cloth below 32 at most about 3 %. No baked shadow from a part that moves against its neighbour.

## STOP A: pictures in `<P>/review/stopA/`

1. Detailed mesh and game mesh in grey, five views, beside sprite and installed model at equal height. 2. Head from 1 m: front, three-quarter, both profiles, back, from above, beside sprite, installed head and masters. 3. Hands and feet close, grip from four sides.
4. Every clip as strips; the blow frame by frame from the victim's eyes, with the traced path of tip and hands from front, side and above. 5. Limb table, gates with numbers, donors with reasons. 6. **What gets better than the installed model, point by point, and what you still see wrong.**

## STOP B: `<P>/review/stopB/`

Painted candidate, not installed: tiers near and far beside the old model and the sprite, head at 1:1, the attack in the game from the victim, walk, run, death, corpse, all gates again on the final GLB. Quick LOD preview only. The game runs from a private hard-linked copy that is deleted afterwards.
After it: panel of three, fixes, recheck, and only then LOD1 to LOD3 (3,400 / 1,350 / 700) and shadow meshes (1,200 / 1,000 / 600 / 350); held things about 50 / 25 / 12 %.

Report at most 30 lines, your own worst points first, absolute picture paths. End your turn at each stop. Nothing into `assets_dev` or `assets_source`, not even for a test; no git writes; no other project; no shared file; no further agents; no deletes except your own files by absolute path. Project at most 2.5 GB; look at `df -h /home` at each stop, below 25 GB free start nothing heavy and tell the lead. Meshy only as a fallback, at most 60 credits, through `tools/creature_meshy.py`; "402" means stop and report. Codex only for pictures, through `claude_shared/codex_slot.sh`. Never kill a process that you did not start and have not just checked with `ps`.

## Review panel of these five

Three Astra reviewers (`gpt-6.3-astra`, xhigh), started by the lead: `leadi_review.sh <model> <round>`. The rest of REVIEW_PANEL.md is unchanged.

## Found on the way
