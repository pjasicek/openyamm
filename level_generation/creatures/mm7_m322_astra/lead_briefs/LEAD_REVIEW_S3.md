# A06 · Stage 3 review and stage 4

The face reads as the same woman at 70 px. The continuous jaw, ear folds, eye direction, mouth and clean
shoulder straps work. Keep their detail. The lacing, eyelets and grain are a big improvement. The hand
stays wrapped. Keep the existing staff and all role names. No further paid jobs. No binding changes
or game runs by you.

1. I cooked the stage 3 LOD0 export into a private extra mount and shot all nine. See review/ingame/s3_*
   against before_* under the same game lighting, skin 1 on the right. Adjust from these actual values.
   The skin reads slightly grey next to the other peasants. Cheek and neck saturation is .20–.23. Warm
   the whole skin range consistently to aim at .26–.30 in game, preserving luma, seam checks and detail.
   Keep the same eyes and avoid any more contrast round them. The dark and red crowns come out bright.
   review/inputs/measure.py recorded hair 133,75,113 / 231,239,199 / 166,75,225. Aim 116,57,89 /
   207,229,176 / 140,57,231, retain strand highlights and depth. Trousers gave 75,46,47 / 201,38,34 /
   166,130,76. Lower A by about 8%, B2 and B3 by 10%. Retain the C looks and B1. Judge against these
   game values rather than forcing each offline sample to match the old number. Keep character contrast.
2. On s3/a, b, c from the back I see a sudden switch from a noisy texture to straight blurred stripes
   two thirds down the hair, clearest in white and blond. Preserve variation and directional fine detail
   into the tips and grade it smoothly across the length. Inspect with mip filtering. The three sharp V
   folds at the hips look stamped on identically front and rear. Break their symmetry a little more and
   soften the creases on the rear, especially B1 and C1. Show before/after. Preserve stage 3 for comparison.
3. Proceed through stage 4 in BRIEF.md in this round with the corrected paint. Protect UV borders at the
   eyes, brows, jaw, straps, ears and lacing. Compare faces directly at the LOD1 and 2 switches. Look
   for colour spikes or holes, shifting mouths, stick fingers or disappearing ears. Show all LODs in motion
   at switch sizes, the grip, rear hair and the line-up. Include shadow LODs, reimport checks, all nine
   looks and all seven clips in the viewer with the actual attachment. Run through the project wrappers
   with the inherited token. Ensure the viewer and any helper processes exit cleanly. Leave replayable
   scripts, final editable blend, export, NOTES.md and review/STAGE4_REPORT.md. Stop before installation.
