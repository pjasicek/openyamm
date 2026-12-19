# Lead: round 2b accepted with three fixes, then stage 3 (Claude, 2026-12-19)

Very good. **Accepted and frozen after the fixes below:** shape, folds, hair, hands, staff, belt, rig, weights, Standing, Walking, Jog, Attack, Cast, Hit, Fidget, the Dead pose. Do the three fixes, freeze again, then stage 3 of `BRIEF.md` completely, then stop before stage 4.

## Fix first (before any Meshy submit)

1. **Throat.** `clay_close`, `head_game`: two angular robe-coloured patches cut into the throat between the collar's front edges, so the skin ends in a hard V. My last brief caused this. In 06 and 07 the opening between the collar's front edges is **bare skin down to the necklace**.
   Only what lies behind and outside the collar's foot is robe. Make the visible faces in the opening skin and move them to the **head set**, so that the set border runs under the necklace and the collar's foot, where nobody sees it. Change region guide, head and body UVs accordingly, repeat the UV gates. Positions, triangles and weights stay.
2. **Death.** He still kneels motionless: the strip shows the same pose from 0.48 to 0.98 s. At most 0.25 s between the knees' touch-down and the start of the fall, and within it the head sinks, the trunk sways at least 8° on the staff and the hand slides. Use the time for a heavier fall (0.35–0.45 s from kneeling to the floor, then the robe settles).
   Total 1.5–1.7 s. The last pose stays exactly the accepted one, `Dead` unchanged.
3. **Strike.** From 0.20 to 0.42 s he stands still with the staff overhead. Reach the top at about 0.30–0.35 s with a slower, loading lift (trunk and hips keep turning and leaning back), then strike without a stop; impact stays at 0.600 s. At the top the gem end points more **behind** him than sideways, like the King (shaft at most 45° from the fore-and-aft direction seen from above). At 0.517 s the shaft may cross
   the chest, not the eyes.
   Gate for 2 and 3: the speed of the chest and of both hands never stays under 0.15 m/s for longer than 0.07 s between start and impact (Strike), or between start and the body reaching the floor (Death). Write the curve into the report.
   Re-run contact, wrist, grip, floor and outline gates on these two clips, new strips and `look_` plates for both. All other clips stay bit-identical.

## Stage 3: points that decide it

Meshy: `tools/run_creature_meshy.sh`, claim `--identity mm6:sor1_astra --budget 60`, **one body and one head retexture** (20 credits). A second draw only if a paint is clearly broken, say why. Release the workspace at the end. HTTP 402: stop and report. Keep task ids, credits and the raw paints.
**Correct the raw paint locally; do not replace it with formula colours** (one earlier character looked like a doll after that).

1. **Face.** A cold, sure sorcerer of about 45. The masters' forehead lines, glabella furrows and dark sockets must go or become faint; the sharp level brows stay dark and full. Brown irises partly under the lid, natural lips, no white specks at mouth or eyes.
2. **Hair and beard.** Strands of masters 06–10, dark brown with darker roots and soft highlights. Short strands painted **over** the polygon edge at forehead, temples, sideburns, cheeks, moustache and throat: no straight or angular border may be seen at 1.3 m. Beard thinning out on the throat. Not a cap.
3. **Skin.** One tone on face, ears, throat, nape and both hands: set border within 3 sRGB levels per channel, hands against face within 8. The side and back views show the collar over the neck: no purple, red or gold may land on neck or nape. Knuckles slightly redder, nails hinted.
4. **Robe.** Heavy wool, fine calm weave with a grain of 5–7 % measured in the game's close shot (pixel against its four neighbours), no wavy lines at 2 m, no soot clouds: fold shading between 0.70 and 1.20 of the median and only along the modelled folds. No seam at the back, under the arms or at the sleeve cuts. Lining the same hue, clearly darker, with form, never black.
5. **Brocade.** Red silk with gold leaves, crisp at 2 m, running true along the straight strips without a jump at the belt, mirror-equal left and right, narrow gold edges. Same on the inside of the collar, motifs scaled to its taper. This is his most recognisable feature: if Meshy smears it, paint it locally from the master's pattern at strip resolution.
6. **Gold.** Warm antique gold painted into the base colour with darker cuts and a soft painted highlight, **metallic 0**: rims, bracers, necklace, rosettes. Not lemon yellow like the old model, not brown bronze. Same gold on the staff's fittings.
7. **Rest.** Grey-blue insert; jewel deep red with a highlight; navy trousers with visible form; brown leather shoes with a dark sole. No thin black lines anywhere.
8. **Staff** by your plan in the 3a report: golden-brown wood with grain along the shaft, copper-brown wraps, gold claw, ruby with a bright core. The foot cap follows the tier.
9. **Tiers** from the native palettes, beside `sor1sta0–4` of all three: **A olive, B red, C purple** robe, collar outside, sleeves, wings, hem and lining by ramp. In B the red brocade must stay readable against the red robe, as the sprite does it. What the sprite keeps equal in all three (skin, hair, gold, trousers) stays equal. Hue constant within ±6° from fold to light, no pastel.
10. **Values.** Aim at the luma targets in `BRIEF.md` through the house's engine-light preview, and look beside `mm6_cle`, `mm6_pmn2` and the old model in the same light. The skirt at least 0.6 of the chest.
11. `claude_shared/TEXTURE_QUALITY_PASS.md` to the end: paint at 4K reduced once, gentle grade, nearest-texel gutter re-fill last, measured targets met.

## Deliver

`review/s3/`: all tiers in Standing with staff (front, three-quarter, side, back) beside the sprites; head front, three-quarter, both profiles, back at 1254 px and from 1.3, 2 and 4 m; `head_pairs.png` beside the colour masters; raw paint against final; both hands; belt, bracers, necklace; brocade at chest, belt and hem; wings; lining;
staff head and foot; Attack, Cast and Strike at the top and at release (front, side, back), with armholes from near; Dead; line-up with three finished characters. `review/STAGE3_REPORT.md` with gates, task ids, credits and what you are not satisfied with.
Look at everything at full size and fix what is wrong first. Blender renders through `tools/heavy.sh 16`. Nothing outside the project folder, no install. Stop.
