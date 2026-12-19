# Stage 4c: leaner far levels (Claude, 2026-12-19; the user agreed)

Only the body's LOD1, LOD2, LOD3 and their shadow meshes change. **LOD0, its shadow, skeleton, clips, variants, ramps, all textures and the sword stay byte-identical.** No Meshy. Today's files are in `work/before_lodcut/`.

| Level | Today | Target | Try |
|---|---|---|---|
| LOD1 | 5,041 | about 3,600 | 4,200 / 3,600 / 3,000 |
| LOD2 | 2,341 | about 1,700 | 2,000 / 1,700 / 1,400 |
| LOD3 | 1,283 | about 900 | 1,100 / 900 / 750 |

1. Build all nine candidates. For each level one sheet at the switching size (450 / 180 / 72 px, true pixels and enlarged 3x): today's level, the three candidates and the next finer level, all three tiers for the chosen one, at Standing front and back, Attack 0.45 and 0.60 s, Sprint mid-stride, Death kneeling, Dead.
2. Take the **lowest count that looks the same at its switching size**; for LOD3 stop earlier if the sword belt, clasp or cord's light edge disappears, even if that is above 900. Say which count you chose and why.
3. Spend triangles where the outline and the colour borders are: head and hair, capelet rim, cape hem, elbows, knees, sword hand. Save them on flat areas: cape field, tunic, greave and boot backs, left hand fingers (one mitten at LOD2), collar's inside, buckles, scabbard, anything hidden under the capelet or tunic.
4. Gates: outline difference to the next finer level at the switch at most 2 % (LOD1), 4 % (LOD2), 5 % (LOD3); area means per region within 3 % of LOD0; no holes, inverted faces, open cape hem, body through cloth or tears in any clip (sample every clip at 30 fps at each level); at most 4 influences; colour borders (cuffs, tunic edge, armholes, hairline) not smeared across stretched UVs.
5. Export to `export/`, prove everything outside the six changed meshes is byte-identical, run reimport parity and the viewer check. Sheets to `review/lods_4c/`, report `review/STAGE4C_REPORT.md` (counts, chosen candidate, gates, limits). Do not install. Then stop.
