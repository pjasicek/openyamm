## Verdict

The pirate and the thirteen works in progress have much better attack silhouettes than the previous batch's weaker humanoids, particularly the goblin soldier, the two dark elves and the archer. I would hold the archer, dwarven soldier and goblin woman before freezing their rigs, because I measured weapon crossings, recovery collisions or severe shoulder deformation. The biggest improvement across the wave would be one shared motion checker that evaluates the exported character, its attachments and the timing the player actually sees.

Reviewed 2026-12-22, 19:34–19:49 CET. Measurements below use zero-based frames. I saved the input hashes, measurements and affected vertex numbers here.

`/home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/astra_reviews/motion/work/measurements.txt`

## Ranked tips

1. **Fix the archer's draw before accepting it.** At Attack frame 12 the half-sized arrow crosses the strap, bodice and skin. Its centreline reaches skin 194 mm from the nock. The earlier clay GLB also crosses between frames 12 and 13. At frame 19 the shaft passes through 23.5 mm of bow along its length. The gate skips scale 0.5. Lift the arrow along the quiver, move the wrist clear of the shoulder, then swing the shaft around the stave. Test every positive scale, including Cast. Preserve the excellent nock alignment from frames 20–30. **Now, half a day.**

   `/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_arc1_opus/scripts/gate.py:35–38`

2. **Finish the dwarf's attack through recovery.** In the 19:48 revision I measured 36° sideways wrist bend during preparation, about 20° at impact, then right bracer against the plait at frame 27 and against the skirt at 31–34. The breeches cross the mail at 10–15 and during Death at 21–27. Ease the haft angle earlier, move the elbow outward during recovery, and solve individual skirt panels against the posed thigh and forearm together. The latest left-hand Death fix worked. **Now, half to one day.**

   `/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m190_opus/scripts/clips.py:77–79,212–225`

3. **Inspect the worst shoulder edges before painting.** I measured exposed edges stretching from 5.5 to 60 mm on the archer's right gusset, 17.7 to 90.8 mm on the goblin woman's right sleeve, and 24.6 to 166 mm on the dwarf's left mail. These faces have unobstructed viewing angles. The likely result is badly stretched weave. Spread the torso-to-arm weight transition over several rings, match seam weights, and add an underarm fold where necessary. Check hip and knee edges separately during the deepest bend. **Now, two to four hours each.**

   `/home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/astra_reviews/motion/work/measurements.txt:152–185,216,238,250`

4. **Extend the existing shared gate runner once.** It already reads GLBs, attachments, LODs, weights and engine interpolation. Add every authored key, subdivisions based on relative surface travel, bidirectional triangle intersections and two close views of the worst contact. Allow specific grip and sewn-seam regions. Subtracting a whole part's worst rest penetration can conceal new contacts elsewhere on that part. A nearest back-facing normal alone also reports false penetration behind open cloth. Test moving upper-body attacks over gait and attachments at the carrier's actual LOD. **Start now, approximately two days shared, reusable next wave.**

   `/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gates/README.md:133–158`

   `/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m190_opus/scripts/gate.py:46–50`

5. **Preview attacks on the gameplay clock.** The pirate's 0.76-second wind-up plays in 0.50 seconds. The proposed goblin soldier and dwarf markers imply 1.60× wind-up speed, the lich 1.53×. Recovery then plays at ordinary speed and can be interrupted. Shorten excess preparation selectively, preserve the readable anticipation and evaluate the transition into recovery. Include the native playback ratio in every report. **Now, a few hours shared.**

   `/home/pjasicek/github/OpenYAMM/game/fx/WorldFxSystem.cpp:2210–2238`

   `/home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/astra_reviews/motion/work/measurements.txt:259–272`

6. **Measure planted patches in world space.** On the pirate's source GLB, ten left sole points within 5 mm of the floor move together by a median 86 mm during Attack frames 29–32. Hit reaches 90 mm. After compensating for bound stride, Walking slides 113 mm and Running approximately 150 mm in short contact intervals. The stride gate accepts disagreement when either estimate fits. Track continuous heel and ball contacts separately across loop boundaries, lock the supporting patch with leg IK, and preserve genuine pivots and toe-off. **Now, one shared day plus clip corrections.**

   `/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/postprocess/stride_audit.py:136–147`

7. **Give heavy blows a supporting leg.** The goblin woman's attack has 111 mm of vertical pelvis travel and effectively zero forward travel. The dwarf's head travels 355 mm fore and aft while his pelvis travels 16 mm. Both keep both feet fixed. Their sprites sell more commitment. Try a short lead step, rear heel lift and explicit return of weight before introducing more arm rotation. **Now, two to four hours per attack.**

   `/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m190_opus/scripts/clips_set.py:32–38`

8. **Make the opening test show the suspect opening.** Batch mode samples only 25% and 75% of each clip on a 14 mm grid. A ray through an empty gap is ignored, while a properly lined deep recess can fail the 25 mm rule. Add tightly framed, front-face-only views at maximum wrist bend, shoulder lift, release and death, with connected suspect pixels highlighted on each colour LOD. **Now, half a day shared.**

   `/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m412_opus/scripts/see_through.py:27–51`

9. **Check corpse support by part.** The pirate's held cutlass remains entirely at least 93 mm above the floor throughout Dead. Roll the forearm and settle the guard or blade against the ground while keeping the grip. Check shoulders, pelvis, heels, hanging cloth and released props independently. **Now, one to two hours.**

   `/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m412_opus/scripts/clips.py:194–197`

## Per character

| Character | Most important work |
|---|---|
| MM8 m412 pirate | Keep the revised sword hand and cut. Fix stance slides and final sword support. |
| MM7 m246 goblin soldier | Excellent travelling chop and high knee. Check accelerated gameplay timing. |
| MM7 m274 sorcerer | Keep the mirrored staff grip. Make the ranged spell origin as legible as the sprite's staff flare. |
| MM8 m620 ragged human | Convincing fist closure. Add compression through the knees and a less symmetrical idle. |
| MM8 lizardman peasant | Keep the jaw and claw attack. Check the running fin against the scarf and the falling skirt. |
| MM7 m442 goblin woman | Repair the sleeve stretch and ponytail crossing the vest and collar at frames 31–33. |
| MM7 m170 Cleric of the Moon | Strong ceremonial silhouette. Differentiate Shoot and Cast through the palms, charge and release. |
| MM8 m424 dark elf man | HIGHWAYMAN's lateral cut and the authored dagger toss are good. Preserve the catch. |
| MM8 m428 dark elf woman | Strong low thrust. Show a little blade flat before and after the foreshortened strike. |
| MM7 m312 dwarf woman | Keep the pocket draw and reverse grip. Inspect the raised shoulder and scissors beside the bun. |
| MM8 m464 vampire townswoman | Preserve the unarmed redesign and hip pose. Curl the attacking fingers more deliberately. |
| MM6 lch lich | Good rigid skeletal movement and collapse. Verify the cast's visible palm and release socket together. |
| MM7 m190 dwarven soldier | Keep DWARFKING's overhead chop. Correct wrist, mail and recovery contacts first. |
| MM6 arc1 archer | Keep the shot and bow drop. Repair the extraction path and right gusset. |

## What works and must stay

- Auditioning donors on the actual body, especially when proportions differ.
- Solving the weapon hand independently, distributing roll through twist joints, and closing fingers around the real grip.
- Two-sided hand strips, native sprite comparisons, separate props, and checking the textured candidate in combat.
- Character-specific fidgets. The elf's toss communicates more personality than another generic breathing loop.

## Where I disagree with the lead or the brief

**The blow need not coincide with maximum tip speed.** The installed pirate peaks at 16.69 m/s at 0.633 seconds, with the tip 287 mm behind him and 2.505 m high. At 0.767 seconds it is 1.198 m forward and 1.639 m high. Keep the existing 0.76 marker. Judge cuts by the sharpened edge crossing the target, thrusts by useful reach, and projectiles by release.

**Donor order should guide searching, not selection.** A convincing inherited gait, authored grip or hybrid attack deserves to win on the target body. Likewise, planted feet should permit a deliberate step.

I reviewed existing pictures, scripts, bindings and measured poses independently. I did not run Blender or the game. The thirteen working folders remain active, so later revisions may supersede these findings.