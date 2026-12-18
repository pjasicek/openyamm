# Lead review of stage 3 (Claude, 2026-12-18)

Accepted, keep: geometry, UVs, weights, clips, region mask and its coverage, tier ramps' hues, blouse clearly ochre, one skin tone across head, neck and hands, no seam at the
set border, no fringes on the apron, seams and stitches, button. **Not accepted: the paint itself.** In `company.png` she is a painted doll beside three painted people.

## The cause

`paint.py` + `pigment.py` + `tailoring.py` throw the Meshy colour away: `skin = constant + 0.135 * detail`, hair = sines, linen = sines, wool = a repeating worm pattern. Put
`meshy/head/texture_urls_0_base_color.png` beside `textures/fmp_head_basecolor.png`: the draw has real skin, lips, lids, lashes, ear folds, fine strands and a woven cap; the result has none of it.
**Turn it round: the Meshy draw is the material, corrections are local and low-frequency.** No new Meshy job is needed.

## A. Paint, again from the draws

1. **Method.** Final = draw, with its broad colour (Gaussian of about 12-25 mm on the surface, per region, not across region borders) moved to the target mean, and its middle and fine detail kept. Formula paint is
   allowed only inside small masks for a named fault and for stitches. First render the raw draws on the model in the six head views (`review/s3b/raw_head.png`) and look: that is the quality to keep.
   Gate, outside the named masks: correlation of luma detail (band 1-12 mm) between draw and final >= 0.85 for face, ears, neck, hair, cap, and its standard deviation 0.75-1.1 of the draw's.
2. **Face.** Named faults in the draw: dark sockets (lift to about half their depth, keep the lid folds and lashes), heavy brow tails, the blouse-coloured patches at the lower neck, a few red blotches, forehead
   lines if any. Keep pores, the soft change of hue on cheeks, nose and chin, the lips' creases, nostrils, the ear's inner folds (the final ears are smooth pads). Eyes from the draw if they sit right on the irises, otherwise yours
   with the draw's lids. She must look at the player calmly, not startled. No loose strands in front of the ears.
3. **Hair.** The back looks like a plank: light bands with knots. Use the draw's fine strands everywhere; lift to a warm near-black brown (mean Y' about 38-44 in the texture), no bands wider than 3 mm, the flow
   towards the tie. The draw has two bad spots near the tie and the tail (tan zigzag): repair these from good hair nearby. Hairline from the draw where it is soft.
4. **Cap.** Cloudy, blurred, moire rings on the crown. Use the draw's linen weave and its creases through the ramps; one seam between band and crown. The hair tie is dark brown as in the masters, not the tier colour:
   take it out of the mask.
5. **Dress.** The worms read as leather. The sprite and the masters show coarse **woven wool, flecked**: dark brown with lighter threads, greyer than yours. Break the pebbles of the draw into crossing short threads, 1.5-2.5 mm, irregular, along
   warp and weft of each panel, the colour near the draw's grey-brown, not red-brown; same scale on bodice, straps and skirt; fades out cleanly with distance (mips), no shimmer, no moire on the skirt's side (visible in `company.png`).
6. **Blouse and apron.** Same: woven linen from the draw, soft diagonal folds; blouse less mustard, between yours and the masters' ochre-tan, still no confusion with skin. The apron's even vertical waves look like a water pattern: replace by two or three
   uneven soft folds, light creases and a little wear at the lower third. Tier C: nearer to the sprite's ochre-orange with yellow in the lights, now it is salmon. Tier A a shade lighter than now.
7. **Hands:** slight redder knuckles, soft finger creases and nail edges from the draw; the hue stays at the face's.

Deliver in `review/s3b/`: `raw_head.png`, `head_pairs.png`, `head_2m.png`, `native.png`, `company.png`, the three tier sheets, `chest.png`, `hands.png`, `edge.png`. Gate by eye: in `company.png` a stranger must not be able to tell which of the four was painted differently. If
they could, go on working before part B.

## B. Stage 4 of `BRIEF.md`, in the same run

- `export/mm6_fmp_astra.glb` after the engine contract in `BRIEF.md`: node `PeasantF2`, variants `fmp_a/b/c`, the seven clips with the accepted lengths (scale keys in Death and Dead kept), three LODs plus shadow LODs.
- **Brightness in the game** decides: your predictions and the targets of the `BRIEF.md` table; cheek Y' 163-168 in the sun, S 0.38-0.42. The lead measures after the install.
- **LOD2 and LOD3:** area-averaged colour, normal and ORM; weave, flecks and strands fade out; mean colour per region within 3 % of LOD0; face, cap, apron and ponytail still read. Pictures of each LOD at its distance.
- Re-import and prove parity with the master in every clip; winding, floor, weights, variants, names, lengths; gait gate with `--candidate` and the proposed binding for Standard and MAW.
- Review viewer as for the male peasant, checked with `claude_shared/check_viewer.mjs`.
- The proposed `actors.yml` binding in `review/STAGE4_REPORT.md`. Do not edit the file itself.
- Keep paint, LOD textures and export as one replayable command, so that a colour correction after the game check is quick.

The PC is shared and busy: run every Blender job through `tools/heavy.sh 16`, one at a time; independent light checks may run side by side.

**No install, no Meshy, nothing outside this project folder.** Append "Lead review fixes" to `review/STAGE3_REPORT.md`, write `review/STAGE4_REPORT.md`. Look at everything at full size first. Stop.
