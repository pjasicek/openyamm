# Lead review of stage 2 (Claude, 2026-12-19)

**Accepted, keep:** the eyes (18 % under the lid), the fuller lips, the fringe now on the forehead, the cowl's U-folds, the skirt flutes (they read now, also in Walk and
Death), the skeleton and weights, Standing, Walk2/Walking (good knee drive through the gown), Jog (lean and flat feet, much better than the donor's heels), Fidget (the
elbows-out hands-on-hips shape reads like the sprite), Death and Dead (thrown back with the arms up, the gown lies over the legs, no empty clothes in the 27 views), the gait gate,
the rigid head. Beads: accepted at 48/32 triangles; their roundness will come from the normal map and paint.

Do **part A** (fixes), then **part B** (stage 3 up to the Meshy submit), and stop **before** any Meshy job.

## A. Fixes

1. **The sleeve mouths face the camera in every clip.** `s2/Standing.png`, `Walk2.png`, `Jog.png`, `Hit.png`, `Fidget.png`, front rows: both bells show their whole white
   lining as round dishes beside the hips, like two shields. The sprite (`m372sa0`, `wa0-wh0`) and the installed model: from the front the bell hangs beside the thigh seen
   **from its outer side**, the pale lining only as a narrow rim at the edge and the tip; the mouth opens downwards and **backwards/inwards** (towards the body and behind it),
   the way a trumpet sleeve falls when the forearm hangs with the palm towards the thigh. In side view (sprite `sa2`) the bell's point hangs behind the hand.
   **Fix:** turn the bell about the forearm in the rest shape and in the sleeve chains so the opening faces back and slightly inward (normal of the mouth plane within 35° of
   the body's back direction in Standing), point down and behind the wrist. **Gate:** in the Standing front view the visible lining area is at most 25 % of the visible bell
   area on each side (count pixels by material); I check `s2/Standing.png`, `Walk2.png` and `Jog.png` again.
2. **The Hit is weak.** `s2/Hit.png`: her arms rise to about 45° and the chest hardly goes back, while the sprite (`m372nb-nd`) and the installed woman throw both arms out and
   up, one above the head, the chest and head far back, the hem dragged. The nobleman's donor reaches horizontal; you kept less than his amplitude. **Fix:** retarget the
   **installed woman's own Hit** (`work/before_install/mm7_m372.glb`, its motion comes from the MM9 female library and was fitted to this sprite; convert through world space)
   and keep the nobleman's speed only if it is stronger at the same pose. 0.875 s. **Gate:** at the peak, both upper arms at least 80° from hanging, one at least 110°; chest
   pitched back at least 20° and the head at least 25° against Standing; hand speed at least the installed clip's; the sleeve points stream behind the arms, no horn shapes.
3. **Head look limits.** `s2/look.png`, bottom row: at 35° down the face sinks into the cowl and the chest skin cuts the lowest fold. The party rarely needs her to look far
   down. Propose `max_pitch_degrees: 20` (keep yaw 60) and show `look.png` at that limit: no chin or chest through the cowl.
4. **Profile (small).** `head_pairs.png` row 3 and 5: the nose reads short and low against 10, the chin a little weak. Tip of the nose 1.5 mm forward, the bridge straight from
   between the brows, the chin 1 mm forward. Landmarks in 08/10 must stay within 2.5 %, the front view must not change. Only this; do not reshape the face.

Refresh `head_pairs.png`, `face_three.png`, the strips of Standing, Walk2, Jog, Hit and Fidget, `look.png`. All stage 2 gates again (contacts, wrists, joins, floor, gait,
look_check).

## B. Stage 3 up to the submit (no Meshy job yet)

1. Clay close-ups of head and hands at 1.0 m (front, three-quarter, profile) after part A: `review/s3/clay_head.png`, `clay_hands.png`.
2. UVs with `claude_shared/uv_atlas.py` (body set and separate 1K head set: face, hair, circlet, face-opening beads, the hood's front band; the face densest). Gate with
   `texture_quality.py`: atlas ≥ 65 %, stretch p90 ≤ 1.5, fragments ≤ 3 %, face texels per metre at least 2,300 in the head set. Freeze them.
3. Region mask (gown, veil with sleeve linings and the veil's inner side, hair, beads if the native palettes move them: measure and say) and the six ramps from palettes
   373-378 (`review/inputs/native_tiers.png`): show `review/s3/regions.png` and `review/s3/ramps.png` (each region's ramp per look beside the native pixels).
4. Prepare the requests (`requests/body.json`, `requests/head.json`: meshy-7, 4K, `enable_original_uv`, PBR; body 01, 03, 02, 04; head 06, 08, 09, 10) and the upload
   GLBs. **Do not claim the workspace and do not submit.** Report the estimated credits.

Deliver `review/STAGE2B_REPORT.md` (short: part A numbers, part B gates, what you will submit). Then stop.
