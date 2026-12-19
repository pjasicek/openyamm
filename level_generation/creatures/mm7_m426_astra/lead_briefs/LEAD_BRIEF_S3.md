# Lead: stage 2b accepted with five fixes, then stage 3, UVs and paint (Claude, 2026-12-19)

Very good. **Accepted, and frozen after the fixes below:** shape, rig, weights, gown and cloak, Walking, Jog, Attack's and Cast's arm and timing, Hit, Fidget's stroke, the Dead pose. Do the fixes, freeze, then do stage 3 of `BRIEF.md` completely and stop before stage 4.

## A. Fix first (before the UV freeze and any Meshy submit)

1. **Wand too long, held too high.** My reach target made you add 100 mm, and in Standing the crystal now stands in front of her throat (`s2b/turntable` 0°, `s2b/collar` 0°). Total length back to **525–535 mm**. In Standing and Fidget the hand is at hip height again (forearm sloping down as in stage 2), the crystal at **bust height beside the keyhole**, never over throat, bow or face
   (`m426sa0`–`sa2`). The reach target at the release of Attack becomes ≥ 88 cm; elbow, aim and speed values stay. Adjust Walking and Jog only where the wand needs it.
2. **One start pose.** Attack, Cast and Hit begin and end with the left forearm 24–26° away from Standing, Death begins 47° away. All four start on Standing's first pose, Attack, Cast and Hit also end on it (every joint within 3°, cloth within 10 mm).
3. **Death, the fall.** From 0.45 to 0.77 s one looks from the front up into the open gown. The front hem follows the shins from the start of the fall: at 0°, ±40°, 3–5 m, 1.5 m eye height nothing above the knee and no lining above it is visible in **any** frame.
4. **Face.** Two dents between and above the inner brows make her scowl (`s2b/fixes` row 11). Halve their depth: stern and sure, not angry. The hairline has square corners at the temples: round them so that forehead and temple are one curve.
5. **Grip.** In Attack thumb and index form an open ring around the shaft (`s2b/hands_feet`). Close them: thumb pad on index and middle finger, finger gap to the shaft ≤ 1 mm, no penetration over 2 mm.

Re-run contacts, wrists, grip, look, floor, gait and the lead's probe for the changed clips; put the values in the report. Show the five points in `review/s3/fixes.png` (before / after, ≥ 480 px).

## B. Stage 3: what decides it

**UVs** with `claude_shared/uv_atlas.py`, defaults of 2026-11-12, gated by `TEXTURE_QUALITY_PASS.md` section 2 (atlas ≥ 65 %, stretch p90 ≤ 1.5, density spread ≤ 1.3). Head set 1K: face, ears, neck **and all skin in the opening of the cloak down to a border that lies under collar, chain and bodice edge**, hair cap and fall together.
If bare shoulders and chest do not fit, the set border runs where the collar or the arm's shadow hides it, never across the open chest. No mirrored UVs on face, bodice front and armband.

**Meshy**: `tools/run_creature_meshy.sh`, claim `--identity mm7:m426_astra --budget 60`; **one body and one head retexture** at 4K on the frozen UVs (20 credits). A second draw only if a paint is clearly broken, and say why. Release the workspace at the end. HTTP 402: stop and report. Keep task ids, credits and raw paints.
**The raw paint is the material, corrections are local and low-frequency.** Formula colours made one earlier woman a painted doll, and over-correction made a sorcerer blank. First render the raw paint on the model in the six head views (`review/s3/raw_head.png`) and look at it. Outside named masks: correlation of luma detail (1–12 mm) between draw and final ≥ 0.85, its standard deviation 0.75–1.1 of the draw's.

1. **Face** as 06–10: a proud, beautiful, dangerous woman of about 35. Level dark copper-brown brows drawn in hairs with tapered ends, grey-green irises with the upper lid shading the top third, one small catchlight, dark lashes, natural muted red lips, soft cheeks. No furrow, no dark sockets, no doll's blush. She looks at the player at 2 and 4 m.
2. **Skin**: one tone on face, ears, neck, chest, shoulders, arms, hands, feet (set border within 3 sRGB levels per channel, hands and feet within 8 of the face). Soft form at collarbones, elbows, knuckles, ankles, heels and toes; hinted nails. Clean feet, no soot. Nothing from cloak, gold or gown may bleed onto skin.
3. **Hair** copper as the sprite (R/B ≥ 3), darker at roots and underneath, long strands that follow the modelled waves from hairline to tip **without a break at the cap**; short strands painted over the polygon edge at forehead, temples and around the ears, so no straight border is seen at 1.3 m. No zigzags, no plank.
4. **Gown**: bodice and skirt by ramp from the native palettes (indices 152–242) for **A red, B violet, C green**, the bodice clearly darker (0.45–0.6 of the skirt) with fine seams as 01. Skirt a calm heavy silk-wool, grain 5–7 % in the game's close shot, long clear folds along the **modelled** folds, 0.62–1.22 of the median, gathers darker at the belt. Rich colours as the sprite, not today's pastel. The inward fold at the hem carries the tier colour, darker.
   The old model had stray red marks on violet and green skirts: gate that no texel inside the tier mask keeps another tier's hue, at every mip down to 64 px.
5. **Cloak**: deep blue-violet outside, darker inside but never black, flutes visible from behind at 5 m (0.65–1.25), the border a light lavender-grey band of even width with sharp, straight edges. Equal in all tiers.
6. **Gold** warm antique (about 190,140,50), darker recesses, soft painted highlight, **metallic 0**: keyhole piping, upper edge, cords, belt (its plates readable), cuffs, armband rims, chain, bow, earrings, hem. Armband middle orange-red leather with a little wear.
7. **Chain and bow** must read as gold at 3 m; a fine contact shadow on the skin below, no black outline.
8. **Wand** painted locally, 256 × 512: red-brown bronze shaft with turned rings, gold knob, wings dark bronze with lighter ribs, the crystal pale cyan-green with bright facets and a light core. Not emissive beyond what the old wand has.
9. **No** thin black lines, soot clouds, pale show-through patches or cut edges anywhere, above all on the gown.
10. **Values**: the luma targets in `BRIEF.md`, measured with `review/inputs/luma.py` through the house's engine-light preview. Earlier characters came out **darker** in the game than in the preview, above all skin and hair: aim at the upper half of the ranges.
11. `claude_shared/TEXTURE_QUALITY_PASS.md` to the end: 4K reduced once, gentle grade, nearest-texel gutter re-fill last, targets met.

## Deliver

`review/s3/`: `fixes.png`; all three tiers in Standing with wand (front, three-quarter, side, back) beside `m426sa0`–`4` of each tier; `head_pairs.png` beside the colour masters 06–10 at 1254 px; head from 1.3, 2 and 4 m; raw paint against final; chest with keyhole, bow and collar; belt, cuffs, armband; both hands; feet; skirt and cloak from near, hem inside and outside; wand head;
Attack and Cast at wind-up and release (front, side, back) with armholes from near; Walking, Hit, Dead; `company.png` beside pfem, fmp, cle and the installed Warlock in the same light. `review/STAGE3_REPORT.md` with gates, task ids, credits and what you are not satisfied with.
**Look at everything at full size first. Ask of `company.png`: is she at least as good as the best of them, and would the user know the sprite at once? Fix what is wrong before you report.** Blender through `tools/heavy.sh 16`. Nothing outside the project folder, no install. Stop.
