# Lead review of round 2b and stage 3a (Claude, 2026-12-19): round 2c (front hair, cloak edge), then stage 3 for the BODY set only, then stop

**Accepted and frozen:** all nine clips (Death with the knees, folded arms, breathing, one hem swing are right now), skeleton, face, body, hands, boots, hood rim, body UVs, region map, both request drafts. Keep `review/s2b/`.

## A. Round 2c: two shape faults

1. **Front hair, third time** (`review/lead_s2b/hairfront.png`: master, your look render, your clay). The gap is closed, but the crown is now a short-haired cap with a swollen rim, random dents running front to back, and corners at the temples. The long hair starts below it as two pointed horns in front of the ears. So she seems to have a man's haircut and two
   strips of hair hung beside it. Do not push points; **build the hair of each side as one lofted sheet**:
   - Draw 7 guide curves per side in 06 and 08, lay them in 3D: each starts **at the parting** (first one at the widow's peak, the last 60-70 mm further back), leaves it sideways, arches 10-15 mm above the skull, passes **over the temple and the upper ear** and runs on without a break into the wave it belongs to on the chest. The first guide is the visible front edge: from the
     peak outward and down, crossing the hairline corner, touching the outer brow end at 15-20 mm distance, then along the cheek as now.
   - Loft one closed surface through them (u along the strand, v across), 5-6 ridges that follow the guides, 3-5 mm high, and join it to your present lower lock at about mouth height with matching rings. Nothing of the cap, no horn, no second layer, no free tip above the chin.
   - The skin line below it stays the soft M, but the hair lies over its outer corners, so from the front the forehead is an open arch as in 06, not an M cut-out.
   - Between hair and hood lining: hair, not black. Fill towards the lining at temple height (your clay shows a black gap there on both sides).
   - **Gate:** new `hairfront.png` with the same three crops. From the parting to the mouth one finger can follow every ridge without a jump: no edge between crown and lock in clay, position jump 0, normal jump ≤ 25° along each guide. Show the guides as coloured lines on the clay too (`hair_guides.png`).
   - Profile: cheek, eye and jaw corner stay free as now. Weights: above the chin 100 % head. Re-unwrap the **head set only** (same gates) and renew `work/head.glb`.
2. **Cloak edge on the shoulders.** It now floats: in `s3a/clay.png` it is a thin board with a sharp corner and an open slit you can look into, in `look.png` a green horn on her right shoulder. Lay the front 60 mm of the edge down to 3-6 mm above skin and bodice, round the corner (radius ≥ 30 mm), roll the edge over with its thickness turned down so that no camera from the front
   looks under it. Keep columns, UVs and weights; check it in all clips at half frames.

Deliver for A: `review/s2c/` with `hairfront.png`, `hair_guides.png`, `look.png`, `close.png`, `busts.png`, `head_pairs.png`, clay from the front, 25° and 45°, and the cloth gate. Look at them beside 06 at full size. If the hair still reads as two parts, do it again before you go on. **Do not submit the head to Meshy.** I look first.

## B. Stage 3, body set

Permission: the user allows up to 60 credits for this model. **Use 10 now: one body retexture.** Claim with `tools/creature_workspace.py claim --project <P> --identity mm6:dru1_astra --owner astra --state creature_3d_progress.json --budget 60`; submit, poll and download through `tools/run_creature_meshy.sh`. HTTP 402: stop and say so. No second draw without me. Refresh `work/body.glb` after
point 2 first. Keep the claim for the head job, and write its state into the report.

1. Render the raw draw on the model first (`s3/raw_body.png`) and keep it. **The draw is the material; corrections are local and low-frequency.** Formula paint only inside small masks for a named fault.
2. **Scales:** crisp overlapping dark leather scales in level rows, one small dull copper stud each, right up to the edges of bodice, hip piece and panel; same size on all three; no blur, no light rim at the panel's edge. If the draw smears them, project them from 01/02/03/04 onto the UVs and blend with the draw.
3. **Skin:** one warm natural tone on chest, arms, hands, legs; slightly redder knuckles and knees, soft creases, nails; no green or leather reflections, no grey patches, no baked shadow. Its mean is the target for the head later: write down Y and saturation.
4. **Gold:** metallic 0, aged, with darker engraving; the scroll on the armlets and the spiral on the buckle readable at 2 m. Belt, bracers and boots one red-brown leather, boots not lighter than the belt by more than 15 %.
5. **Hood and cloak:** one wool velvet, same mean on both (±3 %), fine visible grain, folds at 0.70-1.20 of the median, no pattern, no seam line, no spots, no clouds; lining 25-35 % darker than outside, never black.
6. **Tiers:** region mask + ramps from palettes 722 / 723 / 194 (`mm6_dru1/native_variants/`). Only hood and cloak with lining and rim change. No green left in B or C.
7. **Brightness.** In the game, at the camera of `before/01-close.png`, the installed model gives (Rec.709 Y / saturation): thigh 154 / 0.40, cloak outside A 69 / 0.43, C 45 / 0.39, hood A 81, B 37, C 28, scales 33 / 0.50, boot 37 / 0.70. Targets there:
   thigh 150-160 / 0.36-0.42; cloak **and** hood A 70-80, B 56-66, C 44-52 (the sprites' ratio A : B : C is 81 : 67 : 53), scales 40-46, boot 44-52, gold 85-110. Use the installed model's textures (`assets_source/worlds/mm6/models/mm6_dru1.glb`, read only) to find the factor from texture to game per material and print your prediction. The lead measures after the install.

Deliver `review/s3/`: `raw_body.png`, turntable sheets of the three tiers with the head still in plain colours, `chest.png`, `belt.png`, `hands.png`, `panel.png`, `boots.png`, `cloak_back.png` at full size beside the masters, a sprite comparison for A, B, C, the atlas maps, and `review/STAGE3_BODY_REPORT.md` (short: 2c, credits, what is still weak). Then stop. No install, nothing outside the project
folder except the workspace claim.

Work economically: renders that do not depend on each other may run side by side as long as each goes through `tools/heavy.sh 16`; re-render only what changed.
