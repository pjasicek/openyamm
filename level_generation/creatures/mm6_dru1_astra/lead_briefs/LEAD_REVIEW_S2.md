# Lead review of stages 1c and 2 (Claude, 2026-12-19): do round 2b, then stage 3a (UVs and paint inputs, no Meshy), then stop

**Very good. Accepted, do not change:** face, jaw, neck, profile with free cheek, bodice, belt, hip piece, arms and hands, boot sole and heel, proportions, skeleton, **Attack** (body, step, hands, hold), **Cast** (body, step, hands), Hit, Walking, Jog, strides, release times, cloak in the gaits.
This is the last shape and motion round before the UV freeze. Keep today's pictures in `review/before_2b/`; re-render only what you touch. Ceiling stays 12,000 triangles, 110 joints.

My own render of your candidate: `review/lead_s2/look.png` (`claude_shared/look_check.py`). Use that script for points 1-3, not only your own sheets: its light shows faults yours hides.

## A. Head

1. **Hair above the forehead (worst fault).** In `lead_s2/look.png` two sausages lie beside each other with a black gap between them, and under them sits a separate dark plate with a ragged lower edge. Wanted, as in 06: one closed head of hair. The parting is a groove 3-5 mm deep with hair on both sides of it, never a hole. From the parting each
   side rises 10-15 mm and sweeps outward over the temple in 3-4 broad ridges that run on into the waves below. The hair meets the skin in one smooth M line, flush, first ring weldable to the skin line; the widow's peak is a soft dip of 8-10 mm. Delete the plate. **Gate:** from the six cameras of `look_check` (0/0, ±45/0, 45/-20, -45/20, 60/0) no background,
   lining or black pixel between forehead and hood rim except in the hood's own shadow line of at most 4 mm.
2. **Hood corners in a turn.** At the lower front corner the rim folds into a hanging rag with a torn end as soon as the head turns (`look.png` 2-8). The whole visible rim down to its lowest point belongs 100 % to the head; the cloth behind it blends over 8 cm or more to neck and upper spine, and the corner tucks in behind the hair. No free tab, no tear.
3. **Hair on the chest in a turn.** On the far side the lock becomes a bolster lying across the throat. Blend it later and longer: rigid to the chin, then 14-16 cm to the chest, with the ends of that side sliding up to 5 cm outward (use the hair joints as correctives driven in the weights, the engine only turns neck and head). Judge at 45/20. I will bind her with 45° and 20° limits.

## B. Body

4. **Cloak on the shoulders.** The slit is nearly gone, good. From the front there is still almost no green on her shoulders. Bring the front edge 25-35 mm further forward over the trapezius and the back third of the deltoid, as 01 and 00, and press out the last shadow gap (`busts` 2). Keep the drape method.
5. **Knees** (`boots_5m`): horizontal swollen rings above the cuff. One kneecap plane, a soft hollow beside it, smooth to the thigh. **Ankle:** the fold is a ring like a tyre; make it two shallow diagonal folds.
6. **Elbows:** the bent elbow is a sharp point (`arms`, Cast 0.57, back). Round the outside over two more weight steps; the skin beside the armlet shows twisted stripes at the release: spread the twist over the whole upper arm.

## C. Motion

7. **Standing is frozen:** chest travel 0 cm, donor 2 cm. Breathing: chest 6-8 mm, shoulders 3-4 mm, a weight shift of the hips of 10-15 mm, head 10 mm later, hands follow, hem 5-10 mm. Calm, seamless, visible at 4 m.
8. **Hem in the one-shots is nailed to the floor** (peak speed 0.000 in Attack, Cast, Hit, Fidget). The user hates flapping, but glued cloth looks dead. In Attack and Cast the hem lags and then swings 12-20 cm after the body, once, damped, at rest by the end; in Hit 8-12 cm. No second swing, no legs through it.
9. **Death floats.** From 0.40 to 0.70 s she hangs in the air in a kneeling leap (`Death.mp4`): right for a lich, wrong for her. Keep the jolt, the turn and the flung arms up to about 0.30 s, then the weight wins: **knees hit the floor at 0.50-0.58 s**, trunk goes on over them, hands first, chest and cheek down by 0.90 s, a small settle. Pelvis falls no faster and no
   slower than gravity allows (±20 %). At least one foot or knee is on the floor in every frame. Then Dead: the cloak softer over the calves, no straight board edge at its front side.
10. **Fidget** is a sleepwalker: the arms float crossed in the air, 20 cm in front of her, a flat hand pointing away. Really **folded arms**: forearms against the body under the hair ends (gap ≤ 10 mm), right hand on the left upper arm, left hand tucked under the right one, shoulders relaxed, weight on one hip, then she looks to one side by 20-25° and back.
    If that cannot be had without contact faults, take the sprite's hand to the hair (`dru1fi*`) instead.

Re-run the gates you touch (gait, wrist, cloth, floor, weights, look). Put `look.png` from the shared script, the changed strips and movies, and Dead views in `review/s2b/`. Before you go on, look at each at full size.

## D. Stage 3a: UVs and paint inputs (no Meshy submit, no credits, no workspace claim)

Only when A-C hold to your own eye. Then freeze geometry, weights and clips.

- UVs with `claude_shared/uv_atlas.py` (`TEXTURE_QUALITY_PASS.md` §0). Seams: inside of the arms and legs, back of the boots, under belt and bands, hood along the middle of the back and under the rim, cloak at lining and side edges, hair at its back side. **Head set:** face, neck to the torc, hair. **Body set:** everything else with the hood, so that hood and cloak are one cloth; hands at 1.5 x
  and bodice, belt and panel at 1.25 x the density of the cloak back, lining 0.5 x. Atlas ≥ 65 %, stretch p90 ≤ 1.5, fragments ≤ 3 %, no overlap.
- The skin border between the two sets lies under the torc, so no seam can show.
- Upload views from the masters, request JSONs for one body and one head retexture as in `mm6_cle_astra/requests/` or `mm6_fmp_astra/`, with prompts: one calm natural skin; severe but relaxed face, no frown lines; hair in fine strands with soft highlights, dark warm brown; overlapping dark brown leather scales in rows with a small dull copper stud each, crisp; aged
  gold with engraved scroll on the armlets; red-brown leather with fine grain; plain green wool velvet with fine grain and soft folds, **no pattern, no drawn seam, no spots**.
- Region map (skin, hair, eyes, scales, red leather, gold, studs, cloak outside, cloak lining, hood, sole), checker renders, and a clay close-up of head and hands from the frozen mesh.
- Report in `review/STAGE3A_REPORT.md`, together with round 2b: short, with what is still weak. Then stop. No install, nothing outside the project folder.
