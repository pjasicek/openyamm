# Lead review of stage 2b and brief for stage 3 (Claude, 2026-12-18)

**Head, body, rig and all seven clips are accepted.** She now reads as the woman of the masters, the head turns as one piece, the elbows are straight, the
corpse lies flat. Do part A, then freeze geometry, weights and clips, then part B (stage 3 of `BRIEF.md`). No second stop in between. Stop before stage 4.

## A. Small shape fixes before the UV freeze

No change of outline, landmarks, weights scheme or clip timing. Re-run the gates each one touches (triangles <= 12,000, bones <= 110).

1. **Creases on the skin (08, 07, 10):** two short slits below the cheek and on the neck (08 near 510,727 and 590,790; 07 near 500,715), and a hard dark wedge in front of each ear
   (08 near 560,522; 10 near 670,547) with a square patch edge where the new ear joins. Smooth them: cheek, jaw, ear front and neck are one calm surface.
2. **Neck outline in 06:** small bumps at row 820 on both sides. One straight line.
3. **Strap and sleeve in the unposed master (06, 07):** the sleeve cap stands up as a peak beside the strap (06 near 137,995 and 1120,995), and the blouse bulges beside the collar. In
   Standing it is good. Lower the peak so far that Standing stays as it is and raised arms show no horn.
4. **Nose:** the underside is still a flat shelf with a sharp edge in 06 and 07. Round the wings and the tip a little.
5. **Hair on her right (10):** three short dents above the ear cross the flow. Smooth them into the sweep towards the tie. Hairline corner at the temple (08 near 470,450; 10 near 755,455): a curve.
6. **Ponytail:** in the game view it is a smooth carrot. Two or three lock ridges that can be seen at 2 m and a blunt, uneven end.

## B. Stage 3: UVs, Meshy, post, three tiers

All of stage 3 in `BRIEF.md` applies. Points that decide it, learnt on the two peasants and the guard:

1. **Face.** Calm and friendly. The masters carry forehead lines, shaded sockets, blotches and redness: remove them, no painted frown, no dirt, no freckle noise. Brows soft-edged and level, dark
   brown irises with a small highlight and the upper lid's shadow, natural lips, one faint warm blush. She is about 30 to 35, not gaunt: no dark hollow under the cheekbone.
2. **Hair.** Near-black **brown**, not black and not grey: strands that follow the big locks from the cap to the tie, darker at the roots, soft warm highlights. Hairline at forehead,
   temple, ear and nape fades into the skin with short painted strands over the geometric edge. **No loose strands in front of the ears** (they are in the masters: do not paint them on the cheek).
   No strand turns pale in the light.
3. **One skin.** Face, ears, neck and hands one warm light tan, lighter than the guard, near the finished woman (`mm6_pfem_astra`). Both sides of the set border within 3 sRGB levels per channel,
   hands within 8 of the face. No dark or dotted line along the jaw.
4. **Blouse** clearly **ochre-tan linen**, never skin-coloured: that is the worst fault of the installed model. Beside the face and the hands it must differ at first sight in hue and value. Fine weave,
   seams at shoulder, cuff and collar, the cuff button.
5. **Dress:** coarse dark-brown wool with a fine flecked weave that does not shimmer at 4 m; seams with stitches at strap, neckline and waist; light wear at the hem. Not black, no shine.
6. **Cap, apron, tie and bow are the only tier parts.** A pale lavender-white, B periwinkle, C ochre-orange from the native pixels (789/790/791). The mask covers **every** face of them: both sides of the apron, its edges,
   the band's inside, the bow's back, the cap's underside. The installed woman shows blue fringes in two tiers: gate that no texel of those parts keeps another tier's hue, measured on renders from below and behind as
   well as in UV space. Linen weave, a hem seam with stitches, soft fold shading, light use marks at the apron's lower third. C must not merge with the blouse: at least 15 sRGB levels luma apart or a clear hue step.
7. **Brightness.** The targets per tier are in the stage 4 table of `BRIEF.md`. The game darkens what Blender shows, so keep paint, occlusion and normal strength light: no occlusion baked into the base
   colour, none on forehead and cheeks. Write down your own sRGB means for cheek, neck, hair, bodice, sleeve, apron per tier, next to those of the final `mm6_pfem_astra` and `mm6_pman_astra` textures and what those
   two measure in the game (`mm6_pman_astra/review/STAGE4_REPORT.md`), and predict her game values from that ratio. Sunlit cheek Y' 163-168, S 0.38-0.42.
8. Sharpness: `claude_shared/uv_atlas.py` charts, 4K paint downsampled once, gentle grade, `gutter_fill.py` last, `texture_quality.py` targets met. Seams under the hair, behind the ears, along garment borders and
   down the inside of the arms; none across the face or the front of the neck.

**Meshy:** claim first (budget 60), body and head retexture at 4K on the frozen UVs, 20 credits. One re-draw per set only if a draw is clearly bad; say why. Record task ids and credits, release the claim at the end. HTTP 402: stop and report.

## Deliver

`review/s3/`: all three tiers front, three-quarter, side and back; `head_pairs.png` beside the **colour** masters; the head at 2 m and 4 m from the party's eye height; both hands; cuffs; bow and tie from behind; apron from the side and from
below in all tiers; hem and shoes; the three tiers beside the native sprites (`native.png`); a line-up with the finished woman, the man and the guard in the same light (`company.png`). `review/STAGE3_REPORT.md` with part A, the gates, the numbers of
point 7 and the credits. Look at everything at full size and fix what is wrong first. No install, nothing outside this project folder. Stop.
