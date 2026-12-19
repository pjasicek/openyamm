# Lighter distance levels: the New Sorpigal peasant woman (Claude, 2026-12-18)

The installed model is `work/before_light/mm6_pfem_astra.glb` (sha256 `48450c829bfbda396d632b028583f298c986f2c0971848999e889b8d7c99c298`), identical to `export/`. The user accepted it. They want the distance
levels lighter **if it does not show**. The male peasant just had the same cut: read `../mm6_pman_astra/review/STAGE4_REPORT.md` part E first
and adapt copies of his `../mm6_pman_astra/scripts/light*.py`, `far_maps.py` and `stage6.sh` in this project's `scripts/`. Never write in
his folder.

LOD0 and its shadow stay byte-identical: geometry, weights, clips, materials and full-size images.

| Level | Now | Target | Upper end if the target shows |
|---|---:|---:|---:|
| LOD1 | 5,738 | 4,500 | 5,200 |
| LOD2 | 2,868 | 1,900 | 2,400 |
| LOD3 | 1,434 | 1,000 | 1,250 |

Start at these targets. Do not try lower: on the peasant 4,000 / 1,500 / 750 changed the belt, cuffs, hands and outline.

## Lessons from the peasant

- Collapse both sides of a UV seam together. Fixed seams left too few points elsewhere; loose ones smeared paint across charts.
- If a region breaks, rebuild it from LOD0 instead of reducing the already reduced level further.
- Every reduced vertex keeps a source position with its exact joints and weights. Keep the sole contact points.
- Pull the coarse shadow caster inside the lit body so it leaves no dark spots on it. Closed surface, same counts or fewer.
- Re-bake the LOD2 and LOD3 maps from LOD0 with area-weighted filtering if charts change. Region means within 3 % of LOD0, all three tiers.
- The guard (same cut, just finished, `../mm6_gua_astra/review/LIGHT_LODS_REPORT.md`) ended at 5,040 / 2,200 / 1,200: at the targets his belt
  buckle skewed and sole colour ran up in dark triangles. Check her waist clasp and shoes for both. Compare region means at distance against
  LOD0 filtered the way the installed far maps were.

## This character

- Reduce where nobody sees it: dress lining and legs under the skirt, soles, ear interiors, mouth and eyelids, dense hair and braid strands,
  separate fingers (LOD2 may join them, LOD3 a mitten hand). Keep the outline: hair and braid, shoulders, sleeves and cuffs, waist, the dress
  hem, the clasped hands of Standing, the feet.
- **The skirt is the risk.** It needs enough rings and panels for Walking, Running and Death without corners in the hem or legs coming
  through. Check all clips at every level, and Dead lying on the floor.
- The clasped hands must still read as two hands at 180 px, with no gap or crossing that was not there before.
- Jaw, ears and hair keep their present weights. Do not change how the head turns in this round.

## Gates

- Old level beside new level at 450, 180 and 72 px and at 1.5 times those sizes: Standing, the widest Walking frame, Running, the widest Attack frame and a head
  turned by the binding's limit (60 degrees), from the front, side and back, in `review/lods/light_*.png`. Look at them at full size. Accept a
  count only when you cannot tell old from new at the switch size without a difference image. Otherwise go up in steps to the upper end.
- Outline change against LOD0 at the switch size: LOD1 at most 1 %, LOD2 3 %, LOD3 5 %. If the installed level is already over a limit, say
  so and do not be worse than it.
- Winding, weights, floor on all clips, all three tiers, byte parity of everything in LOD0, the gait gate with `--candidate`, reimport and the
  viewer check.

Run Blender and other heavy work through `tools/heavy.sh 16`. Export to `export/mm6_pfem_astra.glb`, write `review/LIGHT_LODS_REPORT.md` with the final
counts, the outline numbers and why any target was not reached, and update `NOTES.md`. No install, no Meshy, no binding edits, no game runs,
no commits, nothing outside this folder. Stop.
