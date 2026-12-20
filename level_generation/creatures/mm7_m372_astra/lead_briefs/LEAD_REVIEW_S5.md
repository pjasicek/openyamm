# Lead review after the install: the sleeve has become a stump (Claude, 2026-12-19)

The user, in the game, from her right side (`review/hands/user_wrist_report.png`): "hands are bent the wrong way maybe? or something".

**What is wrong.** The wrist bones are almost straight: -2° in Standing, -6° in the walk, palm to the thigh
(`review/inputs/wrist_sign.py`, output in my notes below). The installed old model has the same. The cause is the sleeve. Your
"mouth to the floor" fix (stage 2b) folded each bell into a flat panel in the plane of the arm. Seen from the side
(`review/hands/side_compare.png`: new on the left, old on the right), the sleeve now ends at the wrist like a short tube. The pale
rim crosses the wrist at a slant, and the hand sticks out from the back edge of that tube, so the wrist reads as kinked. The long
bell, which in the sprite (`review/inputs/native_standing.png`, side `m372sa2`) and in the old model hangs **behind the hand** to
about the knee, has disappeared from the side.

**The shape it must have.** A trumpet: a tube from the elbow that widens below it, with a round mouth. The mouth's back point is
long and hangs behind and below the hand. Its front edge is short and sits just above the wrist. The forearm and hand come out of
the **middle** of the mouth. Seen from the side, as in `m372sa2` and the old model, the green bell hangs behind the hand with the
pale lining showing only at its edge. Seen from the front, you see green outside with a thin rim. Seen from behind, green with a
thin rim (the stage 2b rule still holds).

## Fix

1. Rebuild the bell shape on the frozen topology (vertex positions only; UV corners and the painted maps stay). Round, open
   cross-section all the way to the mouth. The wrist sits at the centre of the mouth, within 30 % of its radius in every clip
   sample. The front lip ends 20-60 mm above the wrist; the back point hangs 350-450 mm below it and 60-150 mm behind it
   (in the direction away from her face).
2. The pale rim must not cut across the back of the hand or the wrist in any view. Gate: no lining or rim pixel over skin pixels
   within 40 mm of the wrist, in Standing, Walk2 and Jog, from 0°, 45°, 90°, 135° and 180° on both sides.
3. Keep the stage 2b lining gate: at most 25 % of each bell's visible area from the front, back and both sides (Standing, and the
   widest swing of Walk2 and Jog).
4. Check the hand pose in every clip. The hand hangs relaxed: palm towards the thigh, thumb forward, fingers a little curled
   towards the palm. Wrist bend between -10° (bent back) and +30° (bent towards the palm) in Standing, the walks and Jog. Fidget's hands
   on the hips may go up to +45°.
5. The paint must not stretch: texel density on the bell within 0.7-1.4× its frozen value (`texture_quality.py`, stretch p90 ≤ 1.5).
6. Rebuild LOD1-3 and the shadow meshes from the new LOD0 with the same method and targets. Re-export
   `export/mm7_m372_astra.glb` with the same contract, and re-run the gait gate, floor audit, wrist and contact gates, and the viewer check.
7. Deliver the following:
   - `review/s5/side_compare.png`: sprite `m372sa2`, old model, new model; Standing, both sides, at the camera of
     `review/hands/side_compare.png`.
   - `review/s5/sleeve_four.png`: front, back and both sides, Standing and the widest Walk2 swing.
   - `review/s5/hands_clips.png`: the right and left hand at 1 m in every clip at three times.
   - Fresh `s2/Standing.png`, `Walk2.png`, `Jog.png`, `Hit.png` and `Fidget.png`.
   - `review/STAGE5_REPORT.md`.

No Meshy job. Do not install. Then stop.

## Lead's numbers (signed wrist bend, palm against the thigh; positive = bent towards the palm)

New, Standing: -2.0 both. Walk2: -6.0 to -6.5. Fidget on the hips: +18 to +33.
Old, Standing: -3.7 / -5.0. Walk2: +2 / +9.
