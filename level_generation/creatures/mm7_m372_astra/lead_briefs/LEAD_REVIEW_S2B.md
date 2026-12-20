# Lead review of stage 2b (Claude, 2026-12-19)

**Accepted, keep:** the new Hit (strong, close to the sprite and the installed woman), the profile fix, `max_pitch_degrees: 20`, the clay head and
hands, the frozen UV layout and its numbers, the five regions (beads on their own channel is right: the native necklace changes), the six ramps.

Do **part A**, then **part B** (stage 3 to the end, Meshy included). Stop before stage 4.

## A. One fix: the linings moved from the front to the back

`s2/Standing.png` back row and `s3/regions.png` "Back": both bells now show their whole pale lining from behind, as large dishes beside the
hips. The sprite from behind (`m372sa4`, `wa4-wh4`) shows green sleeves with only a thin pale rim. The front is fixed; the problem moved to the back.

**Fix:** the mouth must open **towards the floor**, slightly inwards, not backwards. The bell hangs as a cone below the forearm, its long point
behind the hand; seen from the front, back or side you see its green outer side and only the rim of the lining. Change only vertex positions
in the rest shape and the sleeve chains. The topology and UVs stay as frozen, and the hashes in `s3/freeze.json` are checked again for UVs only.

**Gate:** the visible lining is at most 25 % of each bell's visible area in Standing from the front, the back and both sides (count pixels
by material, as before). Also check Walk2 and Jog at their widest arm swing. Shape IoU on 02 and 04 should not drop further below 0.86. Refresh the Standing, Walk2, Jog and Fidget strips and
`s3/regions.png`. Run all the stage 2 gates again.

## B. Stage 3

Once the gate in A passes, re-export the two upload GLBs from the corrected rest shape and verify them. Then do the following.

1. Claim: `tools/creature_workspace.py claim --project level_generation/creatures/mm7_m372_astra --identity mm7:m372_astra --owner astra
   --state creature_3d_progress.json --budget 60`. Run `requests/body.json` and `requests/head.json` through `tools/run_creature_meshy.sh`.
   That is 20 credits. Stop on HTTP 402 or on any other spend; release the claim at the end. Keep the raw Meshy outputs untouched under `work/meshy_raw/`.
2. **Sharp face, sharp cloth.** The user rejected a smeared, low-frequency texture on her earlier. Downsample the 4K paint once, to 2048
   and 1024. Use a gentle grade only, and run `gutter_fill.py` last. The final maps must keep at least 85 % of the raw paint's high-frequency energy
   (face, gown, veil, measured separately). Correct locally; never replace the paint with formula colours.
3. Face: eyes with clear irises and dark upper lash lines, natural red lips, warm cheeks, defined brows. The fringe and hair carry strand
   detail in the paint, not a flat cap. Look at the face at 60-80 px as well as at 1 m: it must read as a woman's face with eyes and mouth at
   60 px. Beads: round highlights, so the octagon outline stops reading.
4. Region mask from the **new** Meshy colours, not carried from anywhere. Ramps per region and look, from palettes 373-378, as in `s3/ramps.png`.
   Warm colours (red gown, peach veil, auburn hair) are painted more saturated than a straight luminance map gives.
5. Targets for stage 4 in the game's light are in `review/inputs/luma_before.txt` (old model, same camera). New mean luma per region within
   ±12 % of those values, saturation at least as high. Exceptions: cheek luma 120-140 in every look, and the veil front at least as light as
   before. Give your best prediction now; I measure in the game in stage 4.
6. Deliver `review/s3/textured_looks.png` (the six looks, front, back and side, at 3 m), `review/s3/face_looks.png` (six faces at 1 m and at
   70 px, scaled up with nearest neighbour), `review/s3/raw_vs_final.png` (raw Meshy against final, face and gown crops), `look_check.py` and
   `texture_quality.py` results, and `review/STAGE3_REPORT.md`.

Then stop.
