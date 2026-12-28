# Notes for lead G's five workers (26 December 2026)

Characters: `mm7_m398`, `mm6_ske`, `mm8_m628`, `mm7_m270`, `mm8_m468`; projects `<model>_opus/` (`<P>`). Your lead is lead G. [waves/RULES.md](waves/RULES.md) has the last word; this page adds what is special about these five.
You are the only worker of one character, from the first look to the finished reduction. You are resumed for every round, but write `<P>/README.md` and `<P>/HANDOFF.md` after every step as if you could not be.

## Order of authority

What the user said (task), then the raw bitmaps (`<P>/review/lead_native/*.png`, enlarged; `masters.png` there shows the HD masters), then the task (`lead_messages/<model>.md`), then masters and brief. **Every set of masters here invents things; the task names them.**

## Speed

- Short commands. Split slow work (clips, views, parts, levels, tiers) into independent pieces and run them side by side in one call, within the caps; own checks finish in about a minute. Never skip or thin out a check for speed, and never overload the PC.
- Falls and long clips: film every fourth frame first. A blow: every frame.

## Heavy jobs

`opus_wave/wave_heavy.sh g <cap GB> <command...>`: Blender 6, bake 8 to 12, game 6 with `LOCAL=1`. Three at once for all five of us: put a chain of small steps into one script and one call. At most 6 Blender threads. Waiting is normal.
`opus_wave/leadg_film.sh <model> <body.glb> <out dir> <clips> [held.glb node]` films front, three-quarter and side at once (`STEP=1` every 30 Hz frame, `STEP=4` for falls). Use one reused folder, `<P>/work/film/`. The lead writes to `<P>/work/film/lead/`.

## Bones (four of the five)

- `mm6_lch_opus` is the finished example: `scripts/{skull,bones,sdf,skel,far_parts,line,roots}.py` and the lich lines in `ASTRA_TIPS.md`. Copy scripts and method, **never its skull, face or finished mesh**. Four skulls stand side by side in the end: each must be recognisable as its own sprite.
- Real forms: shafts that thin in the middle, heads and condyles, kneecap, two separate bones in forearm and shin with light between them, wrist and ankle bones, vertebrae with processes, ribs that curve down and forward from spine to breastbone, shoulder blades. No tubes, no balls on sticks.
- **Joints touch.** Today's models show air between bones at hip, shoulder, knee and wrist. A thin dark sinew or cartilage pad inside the joint is allowed where the sprite shows a closed joint; no visible gap from 2 m in any clip.
- Where cloth or armour ends on bone one looks inside: dark lining and closed ends, bones that really go on inside, no view through the body to the landscape that the sprite does not have.
- Each bone rigid on one joint. Only cloth, leather, sinew and mail blend.
- Bone paint: ivory with grain, fine cracks, darker pits and joints, wear on the edges. Not chalk white, not plastic, not one common speckle. Judge it in the game by day and in a dungeon.

## Quality bar in numbers

- LOD0 at most 12,000 triangles. Body atlas 2048, head 1024; median density of the body at least 1,000 px/m; atlas use at least 68 % body and 65 % head; fragments at most 3 %. 28 painted pictures or more, one view of one part each.
- Limbs and lengths against the **native bitmap** at equal height, front and side: thickness within 10 %, heights of elbow, wrist, fingertips, knee and ankle within 1.5 % of the body height. Table at STOP A.
- At STOP A already: `opus_wave/see_through.py`, both gait gates, `attack_review/energy.py`, `attack_review/arm_in_body.py`, `motion_trace/scan.py`, `cloth_motion.py` and `robe_wobble.py` where cloth hangs, look limits at every corner. Tools that write into their own folder are copied first.

## Attack

The installed attacks are the weakest part of all five (`<P>/review/lead_old/`: front, quarter, side). Common fault: **the arm goes up and stands still for a third of the clip, then drops.** Read REVIEW_PANEL.md, section 2 A, and answer its eight points in writing at STOP A.
Audition at least three donors on your own body, filmed side by side from the victim's eyes. No stop longer than two frames between wind-up and blow. Donor clip names only in `<P>/work/`.

## Props that others use

The sword and arrows of `mm7_m398` hang on three Rise of Baa rows and the cutlass of `mm6_ske` on three Xeen rows. They are never changed: yours are new files `<model>_<thing>_opus.glb`.

## STOP A: pictures in `<P>/review/stopA/`

1. Detailed mesh and game mesh in grey, five views, beside sprite and installed model at equal height. 2. Head from 1 m: front, three-quarter, both profiles, back, from above, beside sprite and masters. 3. Hands and feet close, grip from four sides. 4. Every clip as strips; the blow frame by frame from the victim's eyes, with the traced path of
tip and hands from front, side and above. 5. Limb table, gates with numbers, donors with reasons. 6. **What gets better than the installed model, point by point, and what you still see wrong.**

Report at most 30 lines. End your turn at each stop. Nothing into `assets_dev` or `assets_source`, no git writes, no other project, no further agents. Codex only for pictures, through `claude_shared/codex_slot.sh`.

## Viewer (27 December)

`viewer/build_leadg.py` reads `<P>/ready/`, or `<P>/export/` as long as there is no `ready/`: `<model>.glb`, held things and `actors_rows.patch` (against `assets_dev/worlds/<world>/models/actors.yml`) in the same folder. Run it (light, no wrapper), then `SET=leadg opus_wave/compare_viewer.sh <model>`. Do not edit the script; tell the lead what is missing.

## Review panel (user, 27 December: "make the reviewers be astra 6.3 xhigh")

For lead G's five characters all three reviewers are Astra (`gpt-6.3-astra`, xhigh), not two Opus and one Astra as REVIEW_PANEL.md says: `leadg_review.sh <model> <round>` runs `astra1`, `astra2`, `astra3` side by side, each in its own session. Everything else in REVIEW_PANEL.md stays. The workers stay Claude.

`leadg_freeze.py <model> <round>` freezes `ready/` for the panel and writes TASK.md from `leadg_tasks/<model>.md`; then `leadg_review.sh <model> <round>`.

## What the first review panel found although every gate was green (mm7_m398, 27 December)

Check these on your own character, every frame, before STOP B; pictures in `mm7_m398_opus/review/panel1/`:
1. **Cloth under armour or belt comes out over the rim** in raised-knee and twist poses (Attack, Running, Sprint, Death). Count, for every frame of every clip, the cloth vertices outside the layer that should cover them. Look from behind too.
2. **Weapon rolls out and straight back in the wind-up**, and disappears end-on for the victim. Roll about its own axis per frame outside the blow at most about 15 degrees; film from the victim's eyes (1.6 m high, 1.3 m away for melee).
3. Upper arm spins fast about itself while it hardly swings (scan flag): spread it over more frames instead of explaining it away.
4. Upper arm goes through armhole, sleeve or shoulder plate when lifted and when reaching across.
5. Swing foot hangs behind, then jumps: plot toe and ankle forward travel per frame; one acceleration, one braking.
6. Death: the hand opens before the weapon leaves it; the first frame of Hit, Death and Attack must equal the stand, fingers included; loose parts do not end speared by each other; arms rest on the ground, not in the air; nothing dips through the floor.
7. Fingers and thumb touch the grip, no gap.
8. Head at the sprite's size beside the sprite: mood of the brows, size and form of the eyes.
9. Limb widths in sprite pixels at 20 places from the front and side, feet and boots included (toe span, heel height), also with cloth.
10. Rags at the knee fold with the leg and are not cut by the shin.

## What the second panel added (mm6_ske, 2026-12-28)

Bare bones hide nothing. Test before the panel: (1) bone groups against each other in every frame, above all in Death and Dead (knee in the jaw, thigh and arm through ribs, ribs through the shoulder blade); (2) the wrist of the weapon hand: sideways bend against the forearm at most about 30 degrees during the blow, a hilt square across the palm forces it to 55; (3) radius and ulna stay two bones when the hand turns; (4) heel height per frame at lift-off, a jump of more than about 80 mm looks like a pop; (5) the darkest tier in the dungeon at 5 m: arm, weapon and face must stand out from the wall; (6) glowing eyes also in exact profile.

## Stopped at the usage limit (2026-12-28 01:04): how to resume

Workers were told to stop at a safe point; each project's HANDOFF.md has the state. Check disk before trusting it.
1. mm7_m398: check review/panel2/panel.md against the three reports and pictures, send to the worker, freeze 3, last round, then far levels.
2. mm6_ske: worker goes on with review/panel1/panel.md (2 MUST, 12 SHOULD), then freeze 2.
3. mm8_m468 and mm8_m628: worker finishes the STOP B points in lead_messages/, ready/, then freeze 1 (task texts exist in leadg_tasks/).
4. mm7_m270: paint to STOP B, wider attack stance, extra checks (task text exists).
Then far levels, viewer texts in build_leadg.py, HANDOFF table, build_ledger.py, done_g.md last.

**Feet that turn half round (28 Dec).** Three reviewers and all gates passed over it for a round: in Running and Sprint of mm6_ske both feet turned 180 degrees from key to key. `leadg_flips.py <glb> 60` finds it in a second; run it on every export. Fingers and a loosed arrow may show up legitimately, feet, hands and limbs not.

**Loops that do not close (28 Dec).** mm8_m628: 66 mm at the foot in Run, 45 mm at the elbow in Walk, although the gait gates passed. `leadg_loops.py <glb>` prints the four worst joints of every loop; the other four characters are clean (1 mm at most).

**Films go into the project, never into /tmp (28 Dec).** Blender from snap has its own /tmp: the job ends with 0 and SHEET lines, but the pictures are gone. Use `<P>/work/film/lead/...`.

- (28 Dec) **Look between the keys.** The game interpolates position and rotation, but a part hidden by scale (STEP) switches at once: the archer's arrow ran off the string for one frame before release and flew out of the rack. Every part that is hidden, swapped or handed over must stand right at quarter steps too.

- (28 Dec) **One-sided materials show daylight.** The game culls back faces, and `model_backface_split.py` only helps two-sided materials. Edges of plates, crown and hems need an underside of their own; test with rays that meet a back face first.

- (28 Dec, the user) **A skull must be a real skull**: brow, hollow temples, cheek arch, two rows of single teeth, crisp sutures. Copying the sprite's 25-pixel grin literally gave a toy face, and three reviewers passed it because the task named the sprite as the measure. Always set the new head beside the installed one at 1 m before the panel.
- (28 Dec, the user) **Shade colours of the sprite are not regions.** The violet of the lich's mail is the dark side of grey mail; as a region mask it gave blotches.

- (28 Dec) **Install notes for the end:** mm8_m468 needs new impact times in tests/ModelAnimationTests.cpp and tests/ScriptedMapRegressionTests.cpp in the same commit (its ready/INSTALL.md, step 2); ask the other INSTALL.md files for the same.

- (28 Dec) **At the LOD1 switch look at the mouth first**: light teeth in a dark mouth vanish by mixing; they need their own small wedges and a light flat paint (vampire). Check the same on lich, archer and MM6 skeleton.

- (28 Dec) **No pitch-black linings** (user): see lead_messages/ALL_dark_paint.md; measure with leadg_dark.py. Not started. Work was stopped by the usage limit at 11:18; workers were asked to save and stop, state in each HANDOFF.md.
