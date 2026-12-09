# The Bloomstag's blossom antlers (Kore, lane C, kr_bloomstag_claude, line C-13): HD masters of a rigid part

Scope: image generation only. Write only into `level_generation/creatures/kr_bloomstag_claude/references_hd/antlers/`.
No builds, no Meshy, no other files.

These are modelling references for ONE RIGID PART that will be attached to a 3D stag's head: `00_three_quarter.png`
goes to Meshy's Smart Topology to make the part's mesh, the four others paint it. Kore has no native sprites: the
bestiary painting is the authority. Draw ONLY the antlers, never the stag.

## Inputs (attached in this order)
1. `references_hd/concept_crop.png`: the Bloomstag in the bestiary painting (the authority: the great branching
   antlers in pink blossom).
2. For 01 to 04: your selected `00_three_quarter.png`.

## The part (from the painting)
A PAIR of stag antlers joined at their base by a short, narrow, rounded tan-brown base plate (the plate sits on the top
of a deer's head between the ears; no head drawn): two main beams that rise up, out and back from the plate in a wide
V (the spread about 2.5 times their height), each with five or six tines branching upward and forward, the tips
slender. Antler wood is warm grey-brown like old bark, slightly gnarled. Along the upper beams and on every tine,
CLUSTERS OF PINK FLOWERING BLOSSOM (five-petalled cherry-blossom pink with white centres and darker pink buds), dense
toward the tips, with a few small fresh green leaves, as in input 1. The lower beams near the plate are bare.

## Views (1536x1024 landscape, transparent background, no floor, no shadow, no text, the whole part with margins)
| File | View |
|---|---|
| `00_three_quarter.png` | front three-quarter, slightly from above (the plate low in the middle, the beams rising) - generate first, freeze |
| `01_front.png` | from the front (as the stag's face would see them: both beams spread symmetrically) |
| `02_back.png` | from behind |
| `03_left.png` | the part's left side (the stag's left beam nearer the camera, its front toward the image's LEFT) |
| `04_right.png` | the part's right side (its front toward the image's RIGHT) |
Generate 00 first and freeze it; then 01 to 04 from it so all five show one part with the same shape. Near-orthographic
camera, even soft neutral studio light, no cast shadows. At most one corrective regeneration per view.

## Do NOT
Draw any part of the stag (no head, skull, ears or fur); add a stand, wire, wall mount or plaque; change the blossom to
another colour; crop a beam or a tip.

## Per-image checks
Two beams joined by one small base plate; five or six tines each; pink blossom clusters on the upper beams and tips;
bare lower beams; whole part inside the canvas; transparent background; same shape as 00.

## Records
`generation_runs.json` in this folder (prompt, input paths and sha256, outputs, selected flag, reason) and
`selected_views_review.png` here.
