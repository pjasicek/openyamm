# Seventh round (lead F), started 2026-12-26: Claude workers fix Astra's five

Characters: `mm6_mer1`, `mm7_m470`, `mm7_m430`, `mm7_m438`, `mm8_m440`. Projects: `<model>_astra/` (`<P>` below), continued in place. Lead: lead F.
The user, 26 December: "let claude workers fix up anything and everything then, parts of Ogre likely needs to be remodelled" and "keep written down or noted the stuff claude fixed up so its actionable".

**Why:** beside the ten Claude models of 25 December the five are about one tier worse, the merchant two (`review_astra_vs_claude/*.png`). The largest measured difference is the paint: 28 to 54 pictures per character there (about 59 million pixels), 3 to 8 sheets here (about 9 million), stretched by grades and generated grain.

## What applies

- You are a Claude worker. `BRIEF.md`, `ASTRA_TIPS.md`, `BATCH2_NOTES.md`, `BATCH3_NOTES.md`, `BATCH4_NOTES.md`, `REDUCTION_BATCH4.md` and `claude_shared/TEXTURE_QUALITY_PASS.md` apply, and of `BATCH6_NOTES.md` everything except the Astra line. Where they disagree, this file wins, then the later one.
- **You may change anything**: mesh, UVs, paint, materials, weights, clips. What is good stays. Name what you keep and why. Lead F's acceptances at STOP B2 and B3 are withdrawn and protect nothing.
- The raw bitmaps (`<P>/review/lead_native/`) decide on shape, parts and colours. The user's words come before them.
- Nothing into `assets_dev` or `assets_source`, no git writes (no add, commit, stash, reset, restore). No Meshy without the lead's word. Lead E's five projects, all other projects and the shared scripts are read-only: copy a script into `<P>/scripts/`, change its paths, then run it.
- Heavy jobs only through `opus_wave/leadf_heavy.sh <model> <cap GB> <command...>` (`LOCAL=1` for the game). At most three of the five models are heavy at once; waiting there is normal. The disk is 98 % full: reuse one film folder, delete your own temporary pictures (absolute, literal paths).
- The candidate before your work is in `<P>/work/before_claude/`. Never write there.
- Start no further agents. Codex only for painting, through `claude_shared/codex_slot.sh`.

## Paint: the full set of pictures

1. Render your own finished, detailed mesh: **one view per picture**, front, left, back, right, square, the part as large as it fits. Separate sets: face, hair, each hand or both hands large, every garment without what hangs over it, hanging parts alone, metal parts alone, boots or feet, prop. Expect 28 pictures or more.
2. Copy and adapt: `mm8_m456_opus/scripts/{sets,repaint_views,project,merge,compose}.py`, `codex_repaint.sh`, `codex_all.sh`, `references_repaint/CODEX_BRIEF.md` (the best example of a brief: a named material with colours, sheen, wear and "never" lines per set).
3. **Every material must be recognisable without its colour**: leather, wool, linen, fur, iron, wood, bone, skin. The same speckle on all of them is the fault of this batch. Say in the brief what makes each one different, and give each its own roughness.
4. The grade sets hue and brightness only. It never replaces detail: no noise over a soft picture. If the detail is missing, paint that set again.
5. Skin: pores, veins, folds, redder and darker places that follow the anatomy. No cloudy mottling, no wax.
6. UVs: `claude_shared/uv_atlas.py`; body atlas at least 68 %, head at least 65 %, fragments at most 3 %, stretch p90 at most 1.5 (`texture_quality.py`). Linings and hidden surface get a smaller scale. Far levels have their own small textures, not a corner of the near one. If you keep the old UVs, they must meet this.

## Compare with Claude's models, not with the old one

`opus_wave/compare_viewer.sh <model>` puts `<P>/ready/<model>.glb` beside accepted models (same viewer, camera, light, about 10 s) and writes `<P>/review/claude/compare_{body,back,head,hand,side}.png`. Run it early and before every stop, open the pictures at full size and write down in one sentence per picture where yours is still weaker. "Better than the installed one" is not a result.

## Stops

- **STOP A** only if the mesh changes in a way that shows (`mm8_m440`, `mm6_mer1`, others if they decide so): new shape in grey, five views beside the sprite at equal height, head from 1 m, and the clips that the change touches. Before UVs and paint.
- **STOP B**: painted candidate with far levels, shadows, all tiers, game pictures by day and in a dungeon, the comparison pictures, and the gates of `BATCH5_NOTES.md` that your change can affect. If mesh, weights and clips are byte for byte the old ones, prove that instead of running the motion gates again.
- At a stop: report to the lead and end your turn. Name your own faults first.

## The fix log (required, the user asked for it)

`<P>/CLAUDE_FIXES.md`, written while you work, not at the end. One entry per fault, so that somebody who has never seen this model could apply the fix to another one:

```
### F<n>. <the fault in one line, as a player would see it>
- Seen: <view, clip and frame, picture path before>      Severity: <high / medium / low>
- Cause: <what in Astra's work produced it: step, script, input, number>
- Fix: <what you did: script, function, parameters, picture sets, commands>
- Proof: <number before -> after, and picture path after>
- Rule: <one instruction for the next worker, checkable, with the limit>
- Catch it earlier: <the stop and the check that would have shown it>
```

Only what you verified. If a cause is a guess, write "probably". Also list what Astra did well and you kept, in a last section "Kept". Keep one picture before and one after per fault in `<P>/review/claude/fixes/` (JPEG, small).
The lead collects the five logs in `opus_wave/ASTRA_FIXES.md`.

## Added 26 December, after a new word from the user: animations too, attacks first

"Claude to review all the work (including animations, mainly attack ones are problematic), texturing, modeling - and fix up everything it finds." This was said about lead E's batch, "in the same boat"; it holds here as well.
Every worker reviews all clips of his character by [CLAUDE_TOUCHUP.md](CLAUDE_TOUCHUP.md), section "Animation: attacks first", and answers its questions in writing. Where a task says that the clips are good or stay, that is no longer a reason to skip this. A weak attack gets a new donor (three candidates on the own body), not more keys. Report every change of length or hit moment. Films and answers belong to the next stop; findings go into the fix log.

## Added 26 December: final review first, far levels last

The user, in lead E's session: "for every model which is considered "done", spawn 3 reviewers to re-check it for overall quality ... then once everything is DONE DONE, REALLY DONE, reduce tris mainly in lod1-lod3." Procedure: [FINAL_REVIEW.md](FINAL_REVIEW.md). It holds for this batch too.
- **STOP B shows the painted near model (LOD0) only.** Far levels and shadows are built once, at the very end, after three fresh reviewers have found nothing high or medium. This replaces "with far levels" in the STOP B line above. For game pictures the old far levels or a throw-away reduction are enough; say which.
- Thickness of the limbs against the sprite (neck, arms, wrists, waist, thighs, calves, ankles; front and side at equal height; limit 10 %) is checked there, so check it yourself before STOP A or B.

## How the final review is started (26 December)

Common brief for the reviewers: `REVIEWER_BRIEF.md` (independence, tools, report form). One new subagent per scope of `FINAL_REVIEW.md`, all three at once; the prompt holds only the project folder, the scope and a neutral description of the character. Before that `viewer/build_leadf.py` is run again; it accepts models without far levels. Reports: `<P>/review/final/reviewer_<1-3>.md`; the lead's merged list: `<P>/review/final/merged_<pass>.md`.

## Lessons of the first final review (ghoul, 26 December): check them before STOP B

Worker and lead had passed all of these; the reviewer found them by holding single sprite frames beside single model frames.
1. **Hand and weapon attitude at the hit**, not only the path: compare the angle of wrist, fingers and blade with the sprite's hit frame from the side. The ghoul struck with a bent-back open palm instead of hooked claws.
2. **Follow-through:** the striking hand goes past the body as on the sprite's last attack frames; it does not come back on the line it went in on.
3. **Face to the victim at the hit:** at most 8 degrees off to the side.
4. **Toes leave the floor:** `motion_trace/toe_drag.py <glb> <clip>:<stride>`; over 15 cm of drag, look at the film. The gait gates do not see it.
5. **Under cuffs, collars, hems and straps** paint skin or lining 6 to 8 cm deep, matt; never flat black. Bend the joint in the attack and look into the opening.
6. **Hit:** the balance stays over the feet or he takes a step; no backward limbo with both soles nailed down.
7. **Long hair and beards** lag visibly in Running and Sprint and do not fold like corrugated sheet when the head goes back.
8. **Colour in the game beside the original sprite:** same place and light, `render original_sprites x1` in the private copy, mean luma of the large areas. The viewer is brighter and warmer. The ghoul's suit was 2.1 to 2.4 times too light and nobody had noticed. Aim between the sprite and the installed model.
9. **Pattern and contrast of the sprite's materials at 5 m**, not only fine detail at 1 m: spots, seam bands, bright metal points.
10. **Outline overlay** of front and side on the sprite at equal height: shoulder line, crotch, jaw, ears. Limb widths alone miss a trunk that is too short.
11. **Hair locks end in points**; blunt ends and parallel grain look like carved wood.
12. **Projection shadows:** look behind ears, straps and arms for the painted outline of the part in front.
Examples with pictures: `mm7_m470_astra/review/final/merged_1.md`.
13. **Direction of the normal map** (zombie F27): glTF and the game want green = up in the image, so the bitangent runs against v. The zombie's `bake.py` had it along +v, and muscles looked dented when lit from above. Bake one known bump, look at it in the game with light from above, and check the sign in your own bake script before the final bake.
14. **Openings:** look into every tear, sleeve, trouser leg and wound from above, below and in the clips with a magenta background; nothing behind them may be empty.
15. **Speed of the blow:** the hand of accepted models peaks at 7 to 10 m/s; over 11 reads as a cut in the film. No frozen pose after the hit.
16. **Left or right:** check loose or held body parts, gloves and boots for the correct side.
17. **Enlarge the sprite's head to 40 times and list its marks** (socket, bone patch, blood, band) before modelling; two reviewers found four missing marks on the zombie that way.
18. **Cloth that folds over itself** in wide sleeves and tails is drawn black and no opening check sees it: `mm7_m430_astra/claude/turned.py` (call in that project's README) measures the folded share per frame.
19. **Signature marks from every side:** list per sprite side view what the figure is recognised by (ogre: ear-to-ear band with studs; merchant: wide gold V at the neck) and tick each one off at the grey stop. The HD references may have lost them; the native bitmaps decide.
20. **Profile of the head** against the sprite's side frame with a vertical line at the forehead or helmet rim: nose, lips and chin in front of or behind it (ogre: 4 to 5 cm of muzzle missing).
21. **Corpse and kneeling frames** from above, from behind and into armholes and hems: the corpse stays on the floor and is looked at longest.
22. **After the hit** the hand keeps 77 to 95 % of its speed per frame in accepted models; a drop to half in one frame reads as a stop.
23. **Metal** in the game beside the metal of the same figure: painted-in light patterns look like ice.
24. **Never correct skin by day and front view alone:** measure hue (red to blue) and brightness against the original sprite by day and in the dungeon, from the front and from behind, before and after. Lead F asked for "darker, yellow-green" on the ghoul from one day picture; two of three reviewers found the result worse than before.
25. **Clothing is read from the frames where the arms and weapon are out of the way** (hit, death, wind-up), not only from the standing frame. The ogre's club hides his front there: Astra, Claude, the lead and three reviewers all took a crossed harness for a vest, the frame `nd0` shows it at once. Every reviewer 1 lays the front of hit and death frames beside the model.
