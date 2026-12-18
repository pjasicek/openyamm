# Lead review of stage 1b (Claude, 2026-12-17)

Good progress: eyes with lids and irises, lips, a convincing profile, nails, a better hand. Body and garments stay.
Fix these (stage 1c), render the head and hand sets again, then continue straight into stage 2 without stopping.

1. **Midline shading seam.** `clay_06_head_front` and `clay_01_front` show a hard vertical light/dark line down the
   forehead, nose bridge, chin and neck: split or custom normals / unmerged vertices at the mirror seam. Merge and
   recompute so the face shades continuously (check: no duplicate vertices on x = 0, no sharp edges there).
2. **Hair still reads as a swimming cap.** Give it lock-level form: 6–10 broad locks swept from the middle parting
   back to the nape, with grooves 5–8 mm deep between them; the side masses as overlapping waves over the top of the
   ears; a scalloped hairline edge rather than one clean rim; more thickness above the temples (1.5–3 cm off the
   scalp, as 06/07). Replace the wire-thin temple strands (they read as wires) with 2–3 flat tapered lock ribbons per
   side, 1–1.5 cm wide, with thickness or double-sided, curving softly to the jaw as in 06.
3. **Braid.** Angular, twisted-ribbon look. Make it a classic three-strand plait of smooth rounded lobes (each
   strand a tube of ≥ 8 sides, smooth shaded, alternating chevrons), growing out of the hair mass at the nape with
   no gap, the leather tie where 09 shows it, tapering to a small tuft at mid-back (02).
4. **Brows** read as an angry frown in the front view: soften to neutral, or keep only a soft brow ridge and let
   the texture draw the brows.
5. **Hands:** thumb a little longer (the adducted tip reaches the index finger's first knuckle), knuckle bumps on
   the back of the hand, fingertips slightly tapered.

Then do **stage 2 (rig and animate)** of `BRIEF.md` completely, write `review/STAGE2_REPORT.md` (include the 1c
before/after head pictures) and stop. Keep the triangle total ≤ 13k.
