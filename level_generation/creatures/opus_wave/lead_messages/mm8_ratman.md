# mm8_ratman, MM8 ratman with sword: messages of the lead

## Task (2026-12-26, lead H)

Brief: `astra_prompts/mm8/D11_mm8_ratman.md`. Project: `mm8_ratman_opus/`. Work up to STOP A. `../LEADH_NOTES.md` is binding.
I looked at the native bitmaps enlarged (`review/lead_native/`; sprite family `m448`, palettes 449 to 451). Where this task contradicts the brief or the masters, this task wins.

**The user, word for word, binding:**
- "fix his head - it is like WAY too much in front? should be a bit more back and up? and fix his right arm?"
- "hole in his neck"
- "e.g. idle frame 63 - there is some geometry leaking into the head?"
- "attack ratman - first 40 frames is just angling of the right hand, then abrupt swing, it should be like in the first 40 frames also blended like the leg/hip movement ... and also the swing maybe should be blended in there so the swing itself isnt only 20 frames?"
- "like there is on top of his head behind these fur strips ... we can just remove them if it causes this black area and a hole" (no loose fur strips on the head and nape that show dark gaps)
- "what are the streaks on his trousers?" (no near-black streaks on the trousers, in any tier)

**Must get visibly better than the installed model:** (a) the attack, (b) the head, (c) the feet with their boots, (d) the sword, (e) trousers that look like cloth, not like coloured plastic.

1. **Head.** A rat, not an opossum: long tapering snout, round thin ears at the BACK of the head, dark bead eyes, grey-black nose, long upper incisors and shorter lower teeth, mouth open with a pinkish lip and gum, long dark whiskers. Today it is a pale, long, nearly eyeless wedge with stubs of teeth.
   The user found the head of an earlier model far too much in front and wanted it further back and up: carried forward as on the sprite, but no further, on a neck with volume that runs into the hump of the shoulders. Jaw on its own bone; it opens wide in the attack and the death.
2. **Fur.** Short grey-brown fur on head, neck, shoulders and upper arms, with darker mottling, fading into **bare pinkish-tan skin** on forearms and hands. Fur is form in clumps in the detailed mesh, plus paint; a ragged outline at nape and shoulders, no loose cards.
3. **Body.** Hunched, narrow, wiry; legs bent, but only half: he prowls, he does not squat. Hands with long fingers and long white claws; the free left hand hangs open.
4. **Vest.** Sleeveless, off-white to grey, V-collar open in front, torn hem with real thickness, big diagonal folds across the back. Brown belt, small pouch with a silver stud on the RIGHT hip, dark strap end hanging in front.
5. **Trousers** baggy, in the tier colour (A green, B blue, C crimson), ragged edge at mid shin, deep folds at crotch and knee, lit and dark sides as on `tiers.png`; muted cloth, less saturated than today.
6. **Feet: today's bare paws are wrong.** Brown leather boots or wraps with **white cross lacing in front**, open at the toes; big pinkish toes with large pale claws, flat on the ground. The masters show only thin wraps: follow the sprite.
7. **Tail** long, bare, segmented, pink-tan with a dark shaded side, from above the belt to about knee height, thin kinked tip. The hole for it in the trousers is closed.
8. **Sword: today's thin dagger with a cross guard is wrong.** Broad plain single-edged blade like a big knife, straight back, curved edge near the tip, almost no guard, small dark round pommel. New file `mm8_ratman_sword_opus.glb` in the same frame on node `Sword`. The old file stays unchanged: three Xeen rows use it.
9. **Attack** (sprite, `attack_quarter.png`): the sword is drawn up to his own LEFT shoulder, tip back over the shoulder, body crouched and wound up; then a backhand cut sweeps across the front while the body rises and the mouth opens wide; the blade runs far out to his right at shoulder height, the left arm out for balance; back to guard.
   The installed clip is a forehand from the right with the arm held out straight behind for a third of the clip, elbow over-stretched. Audition the sprite's backhand against a forehand, show me both. Legs, hips and chest move from the first frame (the user's point). Hit time today 1.231 of 1.633 s is late: aim at 0.8 to 1.0 s and report it.
10. **Clips:** Standing with breathing, sniffing head and a slow tail; Walking a long low stalking stride, sword level at the hip pointing forward; Running and Sprint fast and low; Death: thrown on his back, legs and arms up, ends flat on the back with knees bent, tail flat on the floor, sword lying by the hand and not standing in the floor.
    Donors to try: `lomm/ORC`, `lomm/LIZARDWARRIOR` and `mm9/LIZARDORC` (tails), MM9 `TROGLODYTE` (hunched, jaw, tail).
11. **Contract:** ids 37 to 39, variants `ratman_a/b/c`, mesh `Ratman`, node `Sword`, height as installed (scale 103.0679). Write `actors_rows.patch` with new strides and hit time. Regression case `mm8_ratman_actor_models_keep_native_roles`: read what it checks.

## Review of STOP A (2026-12-27, lead H): accepted with corrections; make them, freeze the UVs, go on to STOP B

I looked at all boards at full size beside the sprite. Very good, keep: choice of the backhand, its body work and its path through the victim, head carried further back and up, hump and stance, vest with folds in the detailed mesh, laced boots, hands with claws, gaits, fall. No further stop before the freeze: put a before/after sheet of the points below, with the sprite beside each, into `review/stopB/0_corrections.png`.

**Shape, before the freeze**
1. **Neck and collar: no gap.** A black ring runs along the whole collar, seen from the front, from above and at three-quarter (`04_head_game.png`). The user complained about a "hole in his neck" on the old one: this would bring it straight back. The collar lies on the fur, the fur swells a little over its edge, no dark line in any clip or look corner. The same at both arm holes: in the front view black gaps show at the armpits.
2. **Toes and sole.** The toes of the front foot point up and stand off the ground in the stance, in Hit and Fidget. Sprite: thick toes flat on the ground, claws down to it. The boot has a modern block heel with an edge; the sprite has a soft leather boot without a sole. Take the block off, heel low and round.
3. **Head, small things.** Nose: a black button stuck on the tip; make it a wedge that grows out of the snout, nostrils at the side. Snout from the side a little deeper and less like a shrew's. Whiskers all hang down from one point; on the sprite they spread to the sides and forward from both cheeks. Lids give the eye an angry line; now he looks surprised.
4. **Fur outline.** The game mesh is smooth like rubber. Let a few clumps break the outline at nape, shoulder, jaw and the end of the fur on the arm (closed forms in the mesh, no cards, no gap under them: the user's point about the fur strips). The rest comes from normal map and paint.
5. **Trouser hem and vest hem** are regular saw teeth: vary them. The points on top of the pouch go.

**Clips**
6. **Attack, wind-up rests:** the tip stays in one spot from .40 to .60 s (your own red dots). The user said of the old one that the arm angles alone and then the swing comes abruptly. On the sprite (`ab0`, `ac0`) the hand goes up to the left SHOULDER and the blade lies back over it, and the chest turns with it; yours stops at chest height in front. Carry the hand higher and further back and let it move until the blow begins.
7. **After the hit** the arm stands out still from .97 to 1.10 s: run on, turn round, come back in one flow.
8. The sword hand turns 40 degrees in the frame before the hit: spread it, at most about 25.
9. **Tail** keeps one curve in the gaits, in Hit and in the attack. It must swing from root to tip with a lag, and with force in the attack as a counterweight.
10. Running and Sprint: from the front both feet land on one line and the legs cover each other: 4 to 6 cm further apart. No trouser leg through the other.
11. **Hit** is little more than leaning back with the sword still before the snout. Look at `lead_native/hit.png`: more of a jolt in head, shoulder and tail, sword goes aside.
12. Corpse: lapel lies flat, vest does not gape. Stretch of 4.1, 3.9 and 3.6: solve what can be seen in a close-up with a checker, and say which frames remain. Left toes 51 degrees in one frame.

Look limits 35 / +20 / -8: yes.

**Then STOP B** (LEADH_NOTES.md). Watch in the paint:
- Fur: grey-brown with darker mottling, warmer cheeks, dark ears inside grey-violet; ragged change to bare pinkish-tan skin on the forearm, no zigzag line.
- Vest dirty off-white to grey with violet shade in the folds, not cream. Trousers muted cloth with light and dark sides; **no near-black streaks** (the user's words), in all three tiers.
- Boots worn dark brown, lacing dirty white; toes pinkish with dark gaps; tail pink-tan, ringed, darker underneath; blade grey steel with a lighter edge.

## Review of STOP B (2026-12-28, lead H): accepted after six repairs, then the panel

I looked at all boards at full size and filmed every clip (`review/lead_stopB/`). Very good, keep: head and mouth, hump and neck without a gap, hands, trousers and tail, laced boots with toes, backhand cut with the whole body, stalking walk, run and sprint, Hit, fall and corpse. Far better than the installed one.

**Paint** (UVs stay frozen)
1. **Vest: scribbles.** On chest and sides (`3_head.png` quarter, `parts.png` first and fifth picture, `1_tiers_near.png` left) dark violet outlined squiggles stand like letters on flat cloth. Folds are soft valleys with one lit and one dark side that run from shoulder, belt and armpit; the back shows it nearly right. Colour and normal must say the same.
2. **Fur of the upper arms looks like a camouflage sleeve**: big light and dark blotches, and above the elbow a hard round edge (`hands.png` top left, `head.png` from behind) where dark fur stops. Smaller, calmer mottling in the direction of the hair, thinning out over 6 to 10 cm in single hairs into the bare skin, no edge.
3. **Claws of the hands** begin with jagged white triangles; a soft cuticle line instead.

**Shape, small**
4. **Whiskers** cross at one point on the cheek; in the game this is a black star. Root them in two or three rows with 8 to 12 mm between them, thinner towards the tip, a little lighter than black.
5. **Boots:** the front edge stands off the toes like a lid, with a light slit; the sole is a flat slab with a sharp heel edge (`parts.png` fourth picture). Edge down on the toes, slit closed, heel and sole rounded. The gap at the arm holes from the front: no dark line there either.

**Clip**
6. **Attack f14 to f19:** the hand rests at the left shoulder for four to five frames (my film, cells 8 to 10). Let it travel on, up and back, until the blow begins; hit time stays. Bend the tail in a round curve: in all clips the last third stands off as one straight piece with a corner.

Accepted: trouser stretch as you describe it (no visible tear), fast feet in Sprint, sword atlas, claws in sloping ground.

**Then freeze for the panel:** `review/panel1/candidate/` (GLB, sword, rows patch, `sha256.txt`) and `review/panel1/game/` without HUD: 2, 5, 10, 20 m by day and in the tomb, back, face, three tiers, attack from the victim's eyes, walk, chase, death, corpse. No word there about known flaws. Put the same files with `INSTALL.md` and `SHA256SUMS` into `ready/`. Under 2.5 GB. Report in at most 12 lines, then rest.

## After panel 1 (2026-12-28, lead H)

All three want to keep the backhand, the hit time, the head and the face. Work order: `review/panel1/panel.md`, P1 to P14. Order: arms (P2, elbow shape of P3), trunk, trousers, boots, tail (P8, P9), then clips (P1, P4, P5, P6, P7), then paint (P3, P11 to P14).
UVs stay frozen; the changes are moves of vertices and weights. If the crotch cannot rise without tearing the paint, rise it as far as stretch p90 1.5 allows and say so. Afterwards all motion gates on all clips, and the new test over the whole range of the look (P1) becomes part of your gates; keep the script in `scripts/`.
Then freeze `review/panel2/candidate/` and `review/panel2/game/` with the same places and names as in panel 1, plus for each tier one picture of the right arm at 1 m. What you changed goes to `work/changes_panel1_to_2.md` (per point: what, frames, picture), not into the panel folder. Renew `ready/`. Under 2.5 GB. Report in at most 15 lines, then rest.

## After panel 2 (2026-12-28, lead H): four small repairs, then the last recheck

No MUST any more. `review/panel2/panel.md`, T1 to T4, with the pictures named there. Touch only: paint of the left elbow (base colour, roughness, normal), Attack f7 to f21 (right shoulder, chin), the left shoulder cap of the vest, Death f26 to f45 and Dead. Everything else stays bit for bit.
Then gates (look test now with upper arms and shoulder caps), new game pictures, freeze `review/panel3/` (only `candidate/` and `game/`), notes to `work/changes_panel2_to_3.md`, renew `ready/`, HANDOFF.md. The project is at 2.48 GB: tidy your own files in `work/` to 2.2 GB, the far levels need room. Report in at most 10 lines, then rest.

## After panel 3 (2026-12-28, lead H): one last repair, then the far levels

T2 to T4 are closed. `review/panel3/panel.md`, W1: the lip in the left elbow is shape and normals, not paint.
- W1: relax the ridge on the inside of the left elbow over two to three rings (points up to a few millimetres, limb thickness stays), one smoothed normal field across it, weights only if it still pinches when he moves; then feather the relief map along the same locks. Judge on plain grey first, light from both sides, Standing f0 and f63, Attack f22-29, Hit, Death. The right arm, the outer elbow, all other clips and maps stay bit for bit. Sheet for me: `work/pictures_panel3/elbow_before_after.jpg` (grey row, game row at 1 and 2 m).
- P16 only if it is one line.
- **Then go straight on, without waiting, to LOD1, LOD2, LOD3 and shadows** of body and sword by `opus_wave/REDUCTION_BRIEF.md` and `REDUCTION_BATCH4.md` (held things 50/25/12 %). Ears, snout, teeth, claws, tail and the torn vest edge carry the silhouette. LOD2 and LOD3 with repaired UVs or a bake of their own. The golem's scripts (`mm7_m254_opus/scripts/reduce/`) worked well: copy them, do not run them there.
- Renew `ready/` (GLBs with all levels, patch, sha256.txt, INSTALL.md with the values for the regression case and the note that the old `mm8_ratman_sword.glb` stays for Xeen), README, HANDOFF; project under 2.5 GB.
- Report once, at the end: the sheets, one sheet per level at the size of the game beside LOD0, level switches, shadows, triangles, gates, what is not good. At most 15 lines. Then rest.

## Lead's look at the finished ratman (28 Dec)

Accepted: W1 (the lip is gone on grey and in the game), checksums, patch, LOD1 3,436, the far levels in Attack, Walking, Sprint and Death without a fault. The present `ready/` is good as it stands.

One thing is left from the rule of the reduction ("second candidate, if the first is clean"): LOD2 and LOD3 stopped at the first step (1,499 and 899), and both are clean.
1. Copy the present `ready/` to `work/bak_ready1/` first.
2. One try each: LOD3 about 700 to 750, LOD2 about 1,350. Same method, same pictures (18 views at game size, all tiers, from behind). Watch: ears, snout, tail curl, claws, the torn hem, no dark hole at the slit, head not shrinking.
3. Keep a try only if nobody sees a difference at game size and see-through does not rise by more than a fifth. A third try only if the fault sits in one small part. Otherwise the present level stays; both answers are fine.
4. If one is kept: shadows checked against it, `scripts/reduce/ready.sh`, gates, sheets in `review/lods/` renewed, README and INSTALL numbers. In any case write into README what broke, one line per level.
5. Project at most 2.5 GB. Report in at most 8 lines, then rest.

## The user's word on the attack (28 Dec): "feels like low energy behind it? ... can even increase the anim speed?"

This outranks the panel. Hand's top speed in body heights a second and travel of the pelvis (`opus_wave/leadh_energy.py`): accepted attacks: dwarf 6.6 (hit about .60 s), native 6.0 (.40 s, pelvis 31 %), cutpurse 5.7 (.43 s), MM8 warrior 6.9 (.53 s, pelvis 23 %). **Ratman 5.1 at .87 s, pelvis 20 %. Ether knight 4.0 at .90 s, pelvis 11 %, drop 5 %.**
Reason: half of the clip is slow wind-up (hit only at .80 s; the native action hits at .625 s), and then the blow is no faster than others.
1. New Attack: hit at .52 to .58 s, whole clip 1.15 to 1.25 s. Not evenly faster: a quick coil that sinks low (0 to about .3 s), a very short hang of at most two frames, then the cut as an explosion in three to four frames, then a visible run-on with body and tail and a quicker way back.
2. Force from the body: pelvis at least 28 % forward with a real lunge step (foot lifts, lands with the hit, no sliding), drop at least 12 %, chest whips after the hips, head thrusts forward with the mouth opening on the cut, tail counter-swings. Hand top speed at least 6.8.
3. Keep: the backhand from over his left shoulder, grip, edge within 15 degrees at the hit, blade through the victim's chest, no contact with body or free arm. Denser keys through the cut (60 a second) are allowed if the path needs it. New `impact` in the rows and INSTALL.md.
4. Films old, former and new side by side at true speed plus one sheet from the victim's eyes. First finish the running LOD try or drop it if it is not done in a few minutes; the levels take the new clip without change. Then gates, levels in the new Attack, `ready/` renewed. Report in at most 8 lines.

## Lead's look at the new attack (28 Dec)
Accepted: every frame looked at, one flow, the foot lands with the hit, hand 6.9 heads a second, checksums and patch good, LOD2 1,349 accepted, LOD3 stays 899. Rests until the user has looked.

**The user on the new attack of the ratman, 28 Dec: "ratman ok aswell".** The clip is fixed now. No word yet about installing.
