# Lead: stage 5 accepted and installed; lighter LOD2 and LOD3 (Claude, 2026-12-19)

Stage 5 is installed and good in the game: faces, skirts, nape, toes. The user now wants the two far levels lighter **without a visible loss at the distances where the game uses them**.

**Frozen, bit-identical:** LOD0 and LOD1 of actor and wand (geometry, UVs, weights, materials, textures), rig, sockets, all nine clips, variants, paint.

| Level | Used at body height | Actor now | Target | Wand now | Target |
|---|---|---:|---:|---:|---:|
| LOD2 | 72-180 px | 2,592 | **1,800-1,900** | 178 | 100-120 |
| LOD3 | under 72 px | 1,346 | **700-800** | 94 | 30-45 |

The shadow level has the same geometry as its actor level, as now.

1. **Plan each level from LOD0 with a budget per part**, spend where the outline and the colour borders are, and write the table into the report. At LOD3 count: hair outline, shoulders, cloak outline with its light border, belt, skirt, armband, the wand as a line with its crystal. Not worth triangles there: fingers (fist and hand as simple closed shapes), toes, ears, earrings, chain loops, eye and lip loops, inner sides nobody sees.
   At LOD2 keep the face, neck and collar of stage 5; save on hands, feet, legs under the gown, skirt and cloak between the folds.
2. **Enough joints' support stays:** hip, knee, elbow, shoulder, and the gown's and cloak's chains must bend without collapse, above all in Attack, Jog, Death and Dead. No leg or skirt through the cloak, no hole under the arm.
3. **Colours from LOD0's surface** as in stage 5 (sampled, area-averaged, no collapse that pulls UVs over a border). **Texture memory must not grow**; remove stage 5 patches that no longer have a triangle. In the game the forced LOD2 and LOD3 showed short dark lines at the mouth and dark fringes along the gold edges, skirt hem and belt (`review/ingame/lods5.png`, rows 2 and 3): look for gutters or mips without enough padding around the small patches, pad them by at least 8 texels at base size, and check every mip the level can use.
4. **Gates,** against LOD0 in the same pose and light, front, +-35, +-80 and back, in Standing, Walking (two phases), Jog, Attack (wind-up, release), Cast release, Hit, Death mid and Dead; LOD2 at 180, 120 and 72 px, LOD3 at 72, 50 and 30 px:
   - whole figure with wand: mean absolute luma difference <= 4 of 255 for LOD2 and <= 6 for LOD3; outline overlap (intersection over union) >= 0.97 for LOD2 at 180 px, >= 0.95 for LOD3 at 72 px;
   - no connected area over 6 px that differs by more than 24;
   - the stage 5 gates for faces of LOD2 (180 and 120 px), texture lookups, regional means within 3 %, crown height within half a pixel at the switch, contacts and grip, winding, through-cloak.
   If a target cannot be met with these gates, the gate wins: say which part needs the triangles and give the lowest count that passes.
5. Show `review/s6/switch.png`: current level (stage 5), new level and LOD0 side by side at the switch sizes, native size and 4x without smoothing, for all poses above; `forced.png`: both levels at 300 px, only to find errors; `parts.md`: triangles per part before and after.

New exports under the same names in `export/`; keep the stage 5 exports as `work/stage5/`. Run the viewer check and the gait gate. `review/STAGE6_REPORT.md`, short: counts, gates, file sizes, doubts. You do not install. No Meshy. Blender through `tools/heavy.sh 16`. Nothing outside the project folder. Look at every picture before you report. Stop.
