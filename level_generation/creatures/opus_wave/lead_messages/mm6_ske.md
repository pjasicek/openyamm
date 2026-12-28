# mm6_ske, MM6 skeleton with sword: messages of the lead

## Task (2026-12-26, lead G)

Brief: `astra_prompts/mm6/D04_mm6_ske.md`. Project `mm6_ske_opus/`. Common notes: `../LEADG_NOTES.md`.
**First round only up to STOP 0**: study, donors, cutlass (see the end). Body modelling starts when the lead sends you what the first skeleton's STOP A taught.
Colours: A (628) ivory, B (629) yellow, C (630) dark red, from palettes 816 / 817 / 818; the whole bone changes, eyes and cutlass hardly. Check in the tables.

**The user, binding:** accepted on 2026-10-09 after asking for body motion in the attack: "keep the hand-made body motion" (weight back, hips turned, step of the left foot, trunk into the cut). A new attack must have at least as much of it.

### What the sprite shows (`review/lead_native/`)

1. **Tall, long-legged, clean anatomy.** Legs are more than half of the height (feet to hip joint). Small upright skull on a long neck that leans forward. Nothing but bones: no cloth, no sinew strings.
2. **Skull:** smooth high round dome, small face, **calm, almost cheerful wide open grin** as a dark curved gap between upper and lower jaw, from side to side; jaw branch standing clear of the skull. **Round glowing red eyeballs** that fill the sockets: they are his mark. The masters invent angry brow bones, tiny pupils and clenched teeth; not those.
3. **Chest:** ten or so slim ribs per side with air between them, straight breastbone, collar bones, big shoulder blades like wings at the back. One sees through the chest: real gaps, front and back ribs.
4. **Pelvis** a wide open bowl with two wings. Thigh bones set far out, slanting inwards to the knee. Separate shin bones, small feet with long toe bones.
5. **Stance:** legs wide, knees slightly bent, left hand on the hip with the elbow pointing out, right arm low and away from the body with the cutlass pointing forward. Cocky.
6. **Cutlass:** broad curved blade of **coppery brown wood or bronze** with light along the back, S-shaped guard, round pommel. New file `mm6_ske_sword_opus.glb`.

### Clips

- **Attack** (`review/lead_old/front/Attack_0.png`): readable wind-up, but the legs hardly take part, the cut passes beside the victim and ends low at his left knee, then the blade wanders back across his own body. Sprite: blade over the head, chest turned far back, free arm stretched out for balance, then a diagonal cut from high right to low left, recovering across the front.
  Donors: LoMM skeleton and skeleton warrior, bandit; the installed clip as one candidate.
- **Death:** he sinks in the knees, sits down between his shins, tips to the side; ends as a flat heap, skull on the ground at his right, cutlass flat beside it. In one piece. Corpse stays near the place where he died (today it drifts .5 m). The installed fall is 2.8 s: 1.5 to 2 s with weight.
- Walk and run without floating joints; run is a real run.

### Must get visibly better than the installed model

(a) bone forms and joints that touch, (b) skull with the sprite's grin and glowing eyes, (c) bone material: today tier A is chalk white and tier C purple plastic with one speckle everywhere, (d) attack at the victim with legs, (e) far levels in which ribs, forearms and shins survive.
Thin parts at LOD2 and LOD3: plan them now (closed bars from LOD0 vertices, a third thicker at LOD3, see the lich).

### STOP 0 (now)

1. Read everything, look at all native frames, write the ten lines "recognisable from 10 m" into the README. 2. Measure the sprite (limb table, native, front and side). 3. Audition donors for every clip on a simple proxy with his proportions, attack first, film them side by side. 4. Build the cutlass (grey, LOD0). 5. Plan of bones, joints and triangles per part and level. Report with pictures, then stop.

## Review of STOP 0 (2026-12-26, 14:40)

Accepted: measurements, choice of donors, joint plan, cutlass outline. You were right about guard, left hand and tier C: the sprite decides, my text above is corrected by this.
LOD3 at 934 triangles: accepted as plan; at the final reduction you try 800 and show both at the real switch distance. Ribs that survive beat the number.

Until the first skeleton's STOP A arrives, work on the motion on your proxy (it does not depend on the body). No body modelling yet.

1. **Cutlass:** the ends of the guard are bent like pipes with a kink, and larger than on the sprite. Make them a short, even curl, thinner towards the end. The rest stays.
2. **Attack:** the draft reads best of all rows. To fix: (a) hand 5.5 to 6.6 heights/s, gentle start out of the stand; (b) the tip is fastest at the hit or up to one frame before it; (c) at the hit the blade points at the victim, edge first, between chest and belt; the run-through goes on **down to his left hip** as on the sprite, not level at waist height;
   (d) in the draft both feet stay in the wide squat: the 17 cm step must be seen from the front, weight from the right foot to the left; (e) no long stay in the end pose (+.10 to +.40 s is nearly the same picture): let it sink and swing back; (f) wrist limits, arm against ribs and skull, `energy.py`, `motion_trace/scan.py`.
3. **Death:** at .60 to .80 s he sits in the air with both feet off the ground. Knees give way with the feet planted, the pelvis hits the ground, then the trunk tips to his right and the skull follows last. Nothing hovers, no blade in the floor, no sliding feet. The hand lets the cutlass go or lies on the floor with it: flat at rest.
4. **Stand:** the proxy holds the cutlass about 6 % lower than the sprite in the side view. Match it, then check front and side again.
5. Walk, run, sprint, hit, fidget: finish on the proxy, both gait gates.

Show front, three-quarter and side, attack frame by frame, in `review/stop0b/`. Report in at most 20 lines, then stop. Commands: no `cd` in compounds, no inline Python, as you noticed yourself.

## The body may start (2026-12-26, 15:22)

The first skeleton's shape is reviewed: [../LEADG_FAMILY.md](../LEADG_FAMILY.md). Finish your present round (clips on the proxy, pictures in `review/stop0b/`) and go on **without a stop** to the body and STOP A. For you points 1, 3, 5 and 6 weigh most: nothing hides your bones. Hands: long thin finger bones, metacarpals with light between them, a real grip on the cutlass.
Ribs: spine to breastbone, thin, evenly round, with air between them. Joints touch in every clip.

## STOP A: accepted with changes (2026-12-26, 17:09)

Anatomy, ribs, hands, feet, grip and joints are far above the installed model. The attack goes straight at the victim with step and hips. Yes to your question: **thicken and straighten the neck** now.

**Before the UV freeze:**
1. **The smile.** This is his mark, and it is missing: the sprite shows a **wide dark crescent from cheek to cheek**, thick full lower jaw as wide as the face, hardly any teeth. Yours has a small upper jaw with a closed row of teeth in the middle and a lower jaw like a wire bow with empty windows at both sides. Upper jaw wider, lower jaw high and thick, open crescent between them with a dark ground, corners drawn up; teeth small and low, or only hinted.
   Compare at sprite size too (skull 25 px wide): the dark crescent and the red eyes must be what one sees.
2. **Neck** thicker and steeper; processes of all vertebrae rounded, not prisms. Head position after that as on the sprite, then check the clips again.
3. **Right arm** in the stand: the wrist is 6 % too high from the front. Go to the middle between front and side view (about 3 % lower), blade still pointing forward.
4. **Pelvis:** wings larger and closer to the sacrum, a bowl rather than two plates. **Kneecaps** flat shields that sit in the groove, no buttons. **Ankle and wrist blocks**: two or three rounded stones instead of one faceted lump. Outer shin bone 6 to 7 mm.
5. **Death:** the end pose stands on both feet with both knees up, as if he could get up again. One leg falls flat outwards, the other knee may stay up as on the sprite; the pelvis lies down. Thumb out of the floor.
6. **Walk:** the sword arm pumps up to face height in every step. Half of that swing, blade forward and low.
7. Attack: 54 degrees a frame once on the way up: spread it over three frames. The rest is accepted, also 27 to 40 in the blow. Sprint: 7 mm between cutlass and body: make it 15.

Save the new head as `review/stopA/2b_head.png` and export the grey body as `export/mm6_ske.glb`, then go on **without a stop**; I look at it while you unwrap the limbs. If I see something in the skull you get a message before you paint it.

**Paint** (PAINT_OVER_TEXTURING.md, 28 pictures or more): bone is everything here, so it must carry him alone. Ivory with warm shadow in every groove, long grain on the shafts, porous ends, hairline cracks, polished edges, darker old stain at joints, between ribs and in the pelvis. No common speckle. Dark sockets, glowing red eyes (glow mask).
Tiers: whole bone changes: A ivory, B yellow, C dark red-brown, with the grain and dark grooves still visible in C, no plastic. Tier C eyes as you found them. Cutlass: coppery, brushed, dark in the corners, bright along the back; metal map or not, decide by the sprite and say why.
Bake AO between ribs and vertebrae.

**STOP B** as in RULES.md; far levels as a quick preview, they come last. Name your own faults first, at most 30 lines.

## New head accepted (2026-12-27, 21:44)

Paint: sockets nearly black to the edge, eye darker at the rim with one bright spot, dark jaw gap, single teeth, warm ivory bone.

## STOP B: accepted for the panel after five points (2026-12-27, 23:09)

Bone, grin, chest, stance, cutlass and game view are good, clearly better than the installed one.

1. **Straight line across the forehead**, from temple to temple above the brows, in all three heads by day (`2_heads_1m_day_and_tomb.png`): lighter above, darker below. Find out whether it is a border between two paint pictures, a UV seam or a normal-bake edge, and remove it at the source.
2. **Tier C**: yes, lighter by about 25 %, more in the dark parts than in the light ones, so that ribs and arms are readable in the tomb; it stays the dark red-brown of its palette. Its cutlass: bring the copper-red tone back, now it reads as steel.
3. **Eyes**: from 3 m on the sprite's bright red dots must be there. Make the bright core about half as wide as the socket, saturated red, with the black rim kept; check at 3, 5 and 10 m by day.
4. **Attack**: 69 degrees at the upper arm and 96 at the forearm within one frame. Look at those frames enlarged, with the cutlass. If hand or blade flips, spread the roll over at least four frames before the blow without weakening it; the edge must lead at the hit. Same for the arm in Death if it can be seen.
5. **Finger joints of C** as in point 2.

**No far levels now**, they come after the panel. Your plan (bone by bone) is right.

## Panel round 1 (28 Dec, 00:21)

Merged list with 2 MUST and 12 SHOULD: `mm6_ske_opus/review/panel1/panel.md`.

## Repairs after round 1 seen (28 Dec, 01:42)

Accepted for round 2, frozen as review/panel2. Folder size (3.1 GB): old trials in work/tmp and work/v1 go after round 2, work/repaint stays.

## Panel round 2 (28 Dec, 02:02)

`mm6_ske_opus/review/panel2/panel.md`: 9 of 14 closed by all three, 1 new MUST (feet turn over in Running and Sprint), 9 SHOULD. Allowed to delete: work/tmp, work/v1, review/ingame/p2_* and p3_* (own old trials). Next is round 3, the last.

## Repairs after round 2 seen (28 Dec, 02:50)

8 of 10 closed, Lord lines and neck partly. Accepted for round 3, frozen as review/panel3. Then far levels.

## Panel round 3 (28 Dec, 03:08)

0 MUST; four small repairs in `mm6_ske_opus/review/panel3/panel.md`, then far levels. No further panel round: the lead looks himself.

## Far levels seen, accepted (28 Dec, 06:23)

LOD1 3,712, LOD2 1,407, LOD3 767. Compared by the lead with the panel candidate: LOD0 mesh, skin, textures, Attack and Standing identical; the other clips carry the four last repairs. `check_glb` no FAIL, patch applies, loops 0. Ready for the user.

## The user on the skull (28 Dec, 08:59)

"the skull currently much better in the original model". My instructions about calm brow, hardly any teeth and the wide crescent are withdrawn. New head on the basis of the installed skull; stop before the far levels.

## New head seen (28 Dec, 10:23)

Accepted. Before the far levels: close the see-through spot behind the last molars (bright dots on the Lord at 3 m), smooth the jag at the nose bone and at the temple. Then far levels and a new ready/ without a stop.

## Far shapes seen (28 Dec, 11:59)

Accepted: dark sheet closed, 3,712 / 1,406 / 767. Paint by the recipe, final bakes, game round, new ready/.

## Accepted, finished (28 Dec, 13:55)

Checked: checksums, patch, check_glb, clips, skeleton, loops, flips, viewer in all colours and levels.
