# Round 7: fewer triangles

The user asks to lower LOD2 and LOD3, and to try LOD0 and LOD1 as well. The mage is at 11,988 / 7,072 / 3,836 / 2,516 plus the staff
592 / 384 / 160 / 94. House targets are 4,500 / 1,900 / 1,000 for LOD1-3. One ratio for everything, the locked neck ring and the
weights in `reduce4.py` left the head far too dense (2,882 of 7,072 at LOD1).

## Targets (body + head; colour and shadow alike)

| Level | Target | Notes |
|---|---:|---|
| LOD0 | trial at about 10,000, 9,000 and 8,000 | keep the lowest that looks the same at conversation distance and in the extreme poses |
| LOD1 | about 4,500 | at most 5,000 |
| LOD2 | about 1,900 | at most 2,000 |
| LOD3 | about 1,000 | at most 1,100 |

Staff: LOD1 about 250, LOD2 about 100, LOD3 about 50; LOD0 only if it is free. If a target shows a fault at its switch size, use the lowest
count that does not, and tell me which part needed it.

## How

- Separate shares for head, hands, belt and pouches, and the rest. The head gets a lower share than the body at LOD2 and LOD3. Read (do not
  change) `../mm6_cle_astra/scripts/far6.py`, `far6_poses.py`, `far6_score.py` and `../LOD_PLAYBOOK.md`. Head and body must still meet at the neck
  in every pose: reduce the ring the same way on both sides if you unlock it.
- LOD0: take triangles where nobody sees them: flat boot shafts, trouser legs, jerkin back, covered skin, inner mantle, back of the head under
  the hair. Keep the face, fingers, shoulder, elbow and knee loops, and the outline. Same atlas, same maps, no repaint, no visible UV
  stretching, same bones and weights (surviving vertices keep theirs).
- LOD1 keeps LOD0's maps. LOD2 and LOD3 get new far UVs and baked maps from the original LOD0 maps (512 / 256), same colour gate as stage 4 and 5.
- Clips, skeleton, materials, ramps, names and LOD0 textures stay byte-identical. No Meshy.

## Deliver two finished files

1. `export/s7/A/mm6_pmn2_astra.glb`: LOD0 unchanged, new LOD1-3 and shadows.
2. `export/s7/B/mm6_pmn2_astra.glb`: the chosen reduced LOD0 as well.

Plus `export/s7/mm6_pmn2_staff_astra.glb`. Leave `export/mm6_pmn2_astra.glb` (installed) alone.

## Gates

- Both files: winding, house switch scores, colour means, shadow level against colour level, no holes, no lost rope, pouches, cuffs or beard, at the
  switch sizes 450 / 180 / 72 px **in poses** (Standing, Walking, Jog, Attack 0.45 and 0.89 s, Cast 0.80 s, Hit 0.20 s, Death 0.50 s, Dead),
  not only standing.
- B also: contacts, floor, head look and staff grip over all clips, as in round 6b.
- Pictures in `review/s7/`: `lods.png` (old and new level side by side at switch size, and enlarged 3x), `lod0.png` (11,988 against the
  trials: face close-up, shoulder and elbow in Attack 0.45 s, knees in Cast 0.80 s, whole figure from front, side and back),
  wireframes of every level.
- `review/STAGE7_REPORT.md`, short: counts per level split into head, hands, rest; scores old and new; what limited each level.

The PC is busy: at most one Blender render at a time, 4 threads, everything through `tools/heavy.sh`. No install. Write only in this
project folder. Then stop.
