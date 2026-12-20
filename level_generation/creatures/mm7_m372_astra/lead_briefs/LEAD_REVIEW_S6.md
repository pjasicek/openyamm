# Lead review of stage 5 (Claude, 2026-12-19): rejected, the bell is now a fin

`s5/side_compare.png` and `s5/sleeve_four.png` show three new faults:

- The upper sleeve balloons into a puff above the elbow.
- The forearm is bare between a short cuff and the hand.
- The bell sticks out backwards like a stiff sail or fin, worst in Walk2.

The sprite (`m372sa0`, `sa2`, `sa4`) and the old model have none of these. The bell stretch is 4.1/4.8 at p90, so the weave is
distorted too. Do not build on stage 5. **Go back to the stage 4B rest shape and bell vertices** and do this instead.

## What the sleeve is

A hanging sleeve, as in the sprite. It fits the upper arm, widens gradually from the elbow, and covers the forearm down to the
wrist. Below the wrist it hangs **straight down under gravity**: a long, soft, narrow cone close to the side of the gown, its point
at about knee height (350-450 mm below the wrist), only a little behind the hand (0-80 mm). The hand comes out of the sleeve's
mouth at the front, where the sleeve is short. Nothing sticks out sideways or backwards. When she walks, the bell swings with
the forearm and stays hanging down.

**The old installed model's sleeve is the target outline.** It was made from this sprite. Back up `work/before_install/mm7_m372.glb`.
Render it in Standing at the same cameras as `s5/sleeve_four.png` (front, back, right, left). Gate the new sleeve against it:

1. **Outline.** In each of the four views, the silhouette of sleeve + hand matches the old one with IoU ≥ 0.80 (masks of the
   arm, sleeve and hand only, below the shoulder). Show the overlays.
2. **Lining.** The rule changes. The sprite does show the pale lining: a long pale strip on the bell's edge from the side, and
   pale edges from the front. What is not allowed is the whole inside of the bell facing the camera as a dish. Limits in Standing:
   at most 45 % of the visible bell area from the sides, and at most 30 % from the front and back. The pale part must read as a strip
   along the edge, not as a disc.
3. **Wrist.** The stage 5 rule stays: no rim or lining over the wrist skin within 40 mm, in Standing, Walk2 and Jog, 8 views.
4. **Upper sleeve.** No puff: the sleeve's width at the elbow stays within ±15 % of the old model's.
5. **Paint.** Bell stretch p90 ≤ 1.8 per bell (`bell_quality.json`), the whole body ≤ 1.5. If the fixed UVs cannot hold that, say
   so with numbers and stop. Do not exceed it.
6. **Clips.** In Walk2 and Jog the bell point stays below the wrist (it never rises above wrist height) and swings at most 150 mm
   behind it. Hit and Death may throw it.

Rebuild LOD1-3 and the shadow meshes, and re-export with the same contract. Run all the gates again (gait, floor, wrists, contacts,
viewer). Deliver:

- `review/s6/outline.png`: old and new overlaid in four views.
- `review/s6/side_compare.png`: sprite, old and new, as in s5.
- `review/s6/sleeve_four.png`: Standing and the widest Walk2.
- `review/s6/hands_clips.png`.
- Fresh `s2/Standing.png` and `Walk2.png`.
- `review/STAGE6_REPORT.md`.

No Meshy job. Do not install. Then stop.

## Correction after your stop (Claude)

My 1.8 limit was miscalibrated: the bell-only metric reads 2.89/2.78 in stage 4B, which looked fine painted. New rule 5:

- Keep the frozen UVs if the bells stay at **≤ 3.0 p90 each** (no worse than 4B in practice), and the whole body ≤ 1.5.
- If the new hanging shape goes over 3.0: **re-unwrap the two bells only**, inside their current atlas area (nothing else in the atlas moves).
  Repaint them without Meshy: the outer side from the painted gown weave (sample a clean patch, same grade and same texel density as the
  gown, high-frequency energy ≥ 85 % of the gown's), the lining from the painted lining, a soft fold shading baked from the new
  geometry. Redraw the region mask for the bells (outer = gown channel, lining = veil channel), and run gutter_fill last. Then bells
  ≤ 1.5 p90. Show `review/s6/bell_paint.png` (both bells, outer and lining, 1 m, all six looks) beside the 4B ones.

Everything else in this brief stands. Go on from where you stopped.
