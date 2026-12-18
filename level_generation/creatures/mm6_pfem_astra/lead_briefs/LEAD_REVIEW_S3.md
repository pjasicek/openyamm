# Lead review of stage 3 (Meshy paint) — 2026-12-18

Accepted overall: the Meshy draws read as her, the three tiers (lit_distance.png) are right, bodice, sleeves, belt
and buckle are good. Fix these before stage 4 (no new Meshy draw unless a fix truly needs one; budget left 40):

1. Neck seam and colour (lit_a01, lit_a06, lit_a07): an orange/ochre band under the jaw where the 1K head set meets the
   2K body set, and the neck reads flat-fronted and too wide/long in front view. Match skin tone and value across the
   head/body seam (sample both sides, blend in a band on the head set), and check the neck silhouette against
   01/06 (narrow it toward the HD width if the IoU allows; no change to the head).
2. Expression (lit_a06, lit_a07): Meshy painted a frown — vertical furrows between the brows and creased forehead, and
   the brows sit heavy. HD 06/07 is calm and pleasant. Paint out the furrows and forehead creases, lighten/soften the
   inner brow heads. Keep the eyes and lips as they are.
3. Hair colour: browner and darker than the HD auburn/copper (compare 06/07 side by side), and the lower side masses
   go near-black in front view. Shift the hair ramp toward the HD copper and lift the darkest shadows; keep the
   strand detail. (Tier ramps only touch the masked regions; hair is shared.)
4. Hem bands (lit_a00, lit_a01): the green bands are lighter/yellower (lime) and soft compared to HD's deep moss green,
   the white band's edges are ragged/zig-zag and the lowest hem edge is jagged. Make the band edges straight and crisp
   along the UV/geometry lines, and bring tier A's green to the measured 786 band value. Re-check tiers B and C.
5. Shoes: dark flat slabs; give them the HD brown leather value with a visible toe shape highlight and a clean strap.
6. Standing clasp hands (lit_a10): the right hand hovers with the fingers splayed over the left instead of resting on
   it as in HD 05, and the finger creases read as stripes. Adjust the Standing clasp (the fingers close and rest on the
   back of the other hand, no gap, no penetration) and soften the crease paint. Re-run the arm and hand gate on
   Standing and Fidget.

Then redo the 26 comparisons at full size, the distance sheet and the texture_quality numbers. Append a
"Lead review fixes" section to STAGE3_REPORT.md, then continue straight into stage 4 as in BRIEF.md: runtime GLB
`export/mm6_pfem_astra.glb` with LODs, KHR variants pfem_a/b/c, floor audit, a review viewer and NOTES.md, and
`review/STAGE4_REPORT.md`. Do NOT install. Stop after stage 4.
