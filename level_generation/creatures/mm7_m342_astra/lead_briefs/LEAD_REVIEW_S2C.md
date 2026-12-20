# Lead review of stage 2c (m342), 2026-12-19

**Accepted:** the crown locks with the parting, the smooth hairline, the filled crevice, the head UVs (72.5 %), and the raw body paint (`s2c/body_raw.png`: dress, chemise, eyelets,
belt, shoes and sheath all read as the sprite). Head geometry is now frozen too.

Do **stage 3 to the end and stage 4** in this round. Write `review/STAGE3_REPORT.md` and `review/STAGE4_REPORT.md`, then stop before install (I install).

## Stage 3

1. Submit the prepared **head** request (06, 08, 09, 10) on the open claim; archive it like the body. Budget left: 50. At most one re-roll of either set, and only for a fault no paint fix
   can mend (missing face features, eyes off their sockets, wrong colours over large areas); say why before spending it.
2. Body paint fixes, done on the 4K paint before the downsample:
   - **Neckline and upper chest** (front, between the straps and above the chemise): the brown strokes are hair paint on skin. Repaint as skin from her own forearm and shoulder-cap
     colour with the shading kept; the seam to the head set's neck must not show (luma step under 6, hue step under 3° across the seam in a front render at 1.5 m).
   - **Upper back under the hair**: skin where the hair does not cover it at any look pose; brown may stay where the hair always covers it.
   - **Back lacing**: the white chemise panel behind the cross lacing runs unbroken from the waist to the top of the lacing, its sides straight.
   - The **gold mark beside the sheath**: remove it (dress green).
3. Head: face with a calm closed mouth, brown eyes, brows in the brow region, ears and hoops gold, hairline blended into the body set's hair with no step.
4. Gentle grade, downsample once to 2K body and 1K head, `gutter_fill.py` last, `texture_quality.py` targets met on both sets.
5. Nine looks, from the region mask and ramps built from the MM7 palettes `pal343`-`pal351` (the brief's table). Dress ramp on the red channel, hair on green, brows at 60 % of the hair
   value on blue. Check the brightness targets from the brief (dress ±10 % luma and ±0.08 saturation of the old in-game values in `review/inputs/luma_before.txt`, sleeves 175-205,
   cheek 110-125). `look_check.py` sheet for all nine.

## Stage 4

- Runtime GLB `export/mm7_m342.glb` in the contract: mesh `M342`, the clip names and roles as installed (Standing, Walk2, Walking, Jog, Hit, Death, Dead, Fidget), no attachments,
  `KHR_materials_variants` with `m342_aa`..`m342_cc`, LODs as in the brief (try three counts per level, pick the lowest that looks the same at its distance).
- Viewer with every look and clip, checked with `claude_shared/check_viewer.mjs`.
- Candidate in game: `scripts/test_candidate.sh` (copy from `mm7_m352_astra/review/inputs/`) for all nine looks, close shots, and `review/inputs/luma.py` on them against `luma_before.txt`.
- Gait gate with `--candidate`; binding values to use: strides 1.28 / 1.799, look limits 45 / 20.
