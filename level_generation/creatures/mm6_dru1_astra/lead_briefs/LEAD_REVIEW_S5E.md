# Lead review of round 5d in the game (Claude, 2026-12-19): close up accepted, the far faces got worse

5d is installed as v6 (`export/mm6_dru1_astra_v6.glb`). All five seams are gone in the game. **LOD0 and LOD1 are finished: bit-identical from now on, mesh, paint, normals, weights and clips.**

`review/ingame/cmp_lods_v5_v6.png` shows the game at LOD1, 2, 3 (top v5, bottom v6), and your own `s5d/levels.png` shows the same:
1. **LOD2:** the eyes and brows are washed out, her right eye is almost gone; v5 had two clear dark eyes. Dark specks at the hairline, a dark blot by the eye, a skin spike from the cheek into the hair, a straight step across the lock.
2. **LOD3:** a pale wedge from the cheek to the mouth, the hairline runs to a point with skin smeared into the hair, a dark hole and a straight step in the locks.

The game shows LOD2 when she is 200 to 80 px tall (head about 28 to 11 px) and LOD3 below 80 px. That is how the party first sees her, so the face must read there: two dark eye areas with brows, nose shade, lips, an even skin, a clean hairline.

**Do:** LOD2 and LOD3 only. Give the face a layout and paint made for these sizes: bake from the finished LOD0 (colour and normals), not from a shrunken atlas; enough texels and padding for the mips the game really uses; eyes and brows slightly stronger so that they survive. Put the face/hair border on mesh edges so that skin cannot run into hair; a few more triangles in the head are allowed (LOD2 at most 2,700, LOD3 at most 1,600). Locks without steps or holes. Normals of the far face smooth, no single lighter triangle. Body, cloak and clips of these levels stay as they are.

**Judge** at the true sizes 200, 140, 80, 60 and 40 px body height, cooked textures with the game's mip choice, enlarged 6x with hard pixels, at 0°, ±40° and 90°, beside v5, v6, LOD0 reduced to the same size, and pfem. Gate: in the face area, the mean difference from the reduced LOD0 is lower than for both v5 and v6 in every view, and the eye areas keep at least 70 % of LOD0's contrast against the cheek. The change LOD1 to LOD2 at 200 px must not be noticeable.

**Deliver** `work/s5e/candidate.glb`, `review/s5e/far.png` and `far_enlarged.png`, measurements, proof that LOD0/1 and clips are identical, gait and winding, a short "Round 5e" in `review/STAGE5_REPORT.md`. No Meshy, no install, nothing in `export/`, nothing outside this folder. Then stop.
