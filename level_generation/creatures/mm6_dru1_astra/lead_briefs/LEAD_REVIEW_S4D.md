# Lead review of round 4c in the game (Claude, 2026-12-19): one fault left, made by the repair

Installed as v3. Accepted: no dark dots any more, the closed hood and collar, the LOD2/LOD3 hairline. Do not touch those again.

**Fault: saw-tooth shading along the rolled front edge of the cloak.** See `review/ingame/dots_v3.png` (top: v2 left, v3 middle and right), `cmp_zoom_v3.png` (bottom middle) and your own `review/s4c/cloak.png`, right column: the light band on the roll breaks into a row of slanted triangles, one per mesh segment, where v2 had one clean, even band.
It shows in LOD0 at talking distance, so it is worse than the dots were. The numbers passed because nothing measured it.

Find the cause first and name it in the report: the roll's shading carried into the base colour or normal map per triangle, a chart whose quads are cut along the wrong diagonal, normals split per face, or tangents that differ from triangle to triangle.
Then give the roll back what v2 had: one smooth band along its whole length. My suggestion: v2's smooth vertex normals, flat dye and flat normal map on the roll, and only the thin return between roll and lining treated specially (its normals blended from the two neighbours, colour equal to theirs, enough padding for the mips). No light or shadow painted into the dye.

Gates, all on the cooked model, both front edges, the hem and the hood rim, LOD0 and LOD1, tiers A, B and C:
- Along the roll, at a fixed place across its width, luma changes by at most 4 % from one mesh segment to the next and at most 2 % between the two triangles of one quad, under a key light from the left, from the right and from the front. Report the same numbers for v2, v3 and the new one: v3 must fail this test, or the test is wrong.
- The 180-view test of round 4c still passes (no dots, no magenta, no exposed cloth back faces).
- Look at the result yourself at 6x beside v2 before you deliver. If you can see a repeated pattern, it is not finished.

Everything else stays bit-identical to v3. Keep v3 as `export/mm6_dru1_astra_v3.glb`, export over `export/mm6_dru1_astra.glb`, run the gates that the change touches (parity, winding, weights, region means, gait gate).
Deliver `review/s4d/roll.png` (v2, v3, new at 6x: front edge, hem, hood rim) and the measurements, and a short "Round 4d" in `review/STAGE4_REPORT.md`. No install, no Meshy, nothing outside this folder. Stop.
