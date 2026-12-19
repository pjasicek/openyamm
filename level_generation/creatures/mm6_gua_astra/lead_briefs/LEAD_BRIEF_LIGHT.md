# Lighter distance levels: the New Sorpigal guard (Claude, 2026-12-18)

The installed model is `work/before_light/mm6_gua_astra.glb` (sha256 `1a8f5a94e298346ee5d03ec2a39830258b66d654092e8d079052cd820e14cd80`), identical to `export/`. The user accepted it. They want the distance
levels lighter **if it does not show**. The male peasant just had the same cut: read `../mm6_pman_astra/review/STAGE4_REPORT.md` part E first
and adapt copies of his `../mm6_pman_astra/scripts/light*.py`, `far_maps.py` and `stage6.sh` in this project's `scripts/`. Never write in
his folder.

LOD0 and its shadow stay byte-identical: geometry, weights, clips, materials and full-size images.

| Level | Now | Target | Upper end if the target shows |
|---|---:|---:|---:|
| LOD1 | 5,974 | 4,500 | 5,200 |
| LOD2 | 2,987 | 1,900 | 2,400 |
| LOD3 | 1,493 | 1,000 | 1,250 |

Start at these targets. Do not try lower: on the peasant 4,000 / 1,500 / 750 changed the belt, cuffs, hands and outline.

## Lessons from the peasant

- Collapse both sides of a UV seam together. Fixed seams left too few points elsewhere; loose ones smeared paint across charts.
- If a region breaks, rebuild it from LOD0 instead of reducing the already reduced level further.
- Every reduced vertex keeps a source position with its exact joints and weights. Keep the sole contact points.
- Pull the coarse shadow caster inside the lit body so it leaves no dark spots on it. Closed surface, same counts or fewer.
- Re-bake the LOD2 and LOD3 maps from LOD0 with area-weighted filtering if charts change. Region means within 3 % of LOD0, all three tiers.

## This character

- Reduce where nobody sees it: inside the hauberk skirt and coif, soles, separate fingers inside the closed fists (LOD2 may join them), the face
  behind the visor window, mouth and eyelids, buckles. Keep the helmet outline and brim, the visor opening, shoulders, short mail sleeves,
  the skirt hem, both fists round the shaft and the feet.
- **The mail is the risk.** The links stretched at the skirt and sleeve edges in an earlier LOD1, and the far levels once speckled and darkened.
  Both are fixed in the installed model and must not come back: keep those edges protected and keep the method of `scripts/far_mail.py` for
  LOD2 and LOD3 (wire averaged in linear light, filtered normals and ORM). Report the mail means as `review/lods/mail.json` does.
- The halberd is a separate model on `Xbase`: do not change it. Show it in the side-by-side pictures. The fists must still close round the
  shaft at every level, without the shaft showing through a hand that covered it before.

## Gates

- Old level beside new level at 450, 180 and 72 px and at 1.5 times those sizes: Standing, the widest Walking frame, Jog, Running, the widest Attack frame and a head
  turned by the binding's limit (60 degrees), from the front, side and back, in `review/lods/light_*.png`. Look at them at full size. Accept a
  count only when you cannot tell old from new at the switch size without a difference image. Otherwise go up in steps to the upper end.
- Outline change against LOD0 at the switch size: LOD1 at most 1 %, LOD2 3 %, LOD3 5 %. If the installed level is already over a limit, say
  so and do not be worse than it.
- Winding, weights, floor on all clips, all three tiers, byte parity of everything in LOD0, the gait gate with `--candidate`, reimport and the
  viewer check.

Run Blender and other heavy work through `tools/heavy.sh 16`. Export to `export/mm6_gua_astra.glb`, write `review/LIGHT_LODS_REPORT.md` with the final
counts, the outline numbers and why any target was not reached, and update `NOTES.md`. No install, no Meshy, no binding edits, no game runs,
no commits, nothing outside this folder. Stop.
