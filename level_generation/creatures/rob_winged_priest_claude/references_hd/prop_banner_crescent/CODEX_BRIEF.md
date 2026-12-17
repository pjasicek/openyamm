# Codex brief: prop masters of the crescent with two banners (Harbinger B, Ritualist C; `rob_winged_priest`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` §4.1. The Harbinger of Baa (tier B, `xm1017`) and
the Ritualist of Baa (tier C, `xm1018`) carry on their upper back ONE crescent moon with two rods and two cloth
banners (not the Apostle's four crescents, whose prop is `../prop_wings/`). The production lane models this part
separately (Smart Topology from the prop's 00, cloth banners possibly as simulated strips), so it needs masters of
the part ALONE, without the priest.

Scope: image generation only. Write ONLY into
`level_generation/creatures/rob_winged_priest_claude/references_hd/prop_banner_crescent/` (and its `tier_c/`). Do not
edit any other file, do not run builds, do not call Meshy.

## Inputs (in this order)

1. `references_hd/tier_b/02_back.png`: the accepted Harbinger master from behind: **the part's shape and its tier B
   paint authority** (silver crescent, rods, black banners with the silver sun-ring emblem).
2. `references_hd/tier_b/00_three_quarter.png`: the same part in three-quarter, on the priest.
3. `references_hd/tier_b/04_right.png`: the same part from the side (edge-on).
4. `references_hd/tier_c/02_back.png`: the accepted Ritualist master from behind: **tier C paint authority** (gold
   crescent, gold rods with tassels, navy banners with gold stars).
5. `level_generation/creatures/rise_of_baa/native/xm1017/standing_views.png`: Maestro's ORIGINAL Harbinger sheet
   (transparent PNG, palette index 0 is background; views 0 front, 1 front three-quarter, 2 side, 3 rear
   three-quarter, 4 back; in view 0 the priest's right hand is on the IMAGE LEFT).
6. `level_generation/creatures/rise_of_baa/native/xm1018/standing_views.png`: the same for the Ritualist.

## Deliverables (transparent background, 1024 x 1536 portrait, unresized image-generation returns)

| File | View of the part alone, in the place and scale it has on the priest's back |
|---|---|
| `00_three_quarter.png` | the part as on the priest in tier B 00 (seen from the front-right three-quarter): crescent, rods and banners in the same angle |
| `01_front.png` | straight from the FRONT (the side that faces the priest's back, as if the priest were invisible): its right banner (the priest's right) on the IMAGE LEFT |
| `02_back.png` | straight from BEHIND, exactly as in input 1 without the priest |
| `tier_c/00_three_quarter.png`, `tier_c/01_front.png`, `tier_c/02_back.png` | the SAME shapes as the tier B images, repainted in tier C (input 4) |

Order: B 00 first; then B 01 and B 02 with B 00 as an extra input; then the three tier C images, each as a REPAINT of
the same-named tier B image (keep every outline). Also `generation_runs.json` and a `selected_views_review.png`
showing all six. Raw returns in `raw/`. At most one corrective regeneration per image. Keep each image generation
return's own alpha unchanged: do not threshold, key, copy or rebuild alpha (Claude zeroes the RGB under alpha 0).

## Prompt content (adapt per view)

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. A clean 3D modelling reference of ONE accessory from an existing game
character (inputs 1-4), shown ALONE: no priest, no body, no head, no cape, no clothing. The accessory floats in the
pose and scale it has on his back, centred, generous transparent margins, near-orthographic camera, transparent
background, no floor, no shadow, no text, even soft neutral studio light. Semi-realistic game materials, sharp detail.

The part (shape as in inputs 1-3):
- A large CRESCENT MOON plate, horns pointing UP, worn flat across the upper back between the shoulder blades,
  ornate embossed filigree on its outer face, a small square mounting plate at its centre bottom (where it straps to
  the back); about as wide as the priest's shoulders.
- From behind the crescent's centre, TWO thin straight metal RODS rise diagonally up and outward in a V, each ending
  above and beyond the shoulder in a small finial (tier C: a gold tassel hanging from each finial).
- From each rod, near its outer end, a long rectangular cloth BANNER hangs straight down beside the body to about
  knee height (in the priest's scale), its top edge gathered on the rod with a scalloped white-lined valance, its
  bottom edge straight (B) or scalloped (C). The banners hang in soft vertical folds, flat to the camera in the back
  view.
- Tier B paint: polished SILVER crescent and rods; BLACK banners, each with a large silver flaming SUN-RING emblem
  at mid-height.
- Tier C paint: polished GOLD crescent and rods with gold tassels; deep NAVY-BLUE banners scattered with small gold
  STARS, white-lined valance.

Do NOT: draw the priest or any part of him; add straps, a harness, chains or extra banners; change the number of
rods (two) or banners (two); crop the rods' finials or the banners' hems.

Checks per image: exactly one crescent, two rods, two banners; nothing of the priest; the part's shape and scale as
on the priest's back in inputs 1-3; true transparent background; 1024 x 1536; tier C images with the exact outline
of the same-named tier B image.
