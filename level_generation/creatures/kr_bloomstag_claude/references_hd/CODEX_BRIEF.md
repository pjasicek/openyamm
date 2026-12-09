# The Bloomstag (Kore, lane C, kr_bloomstag_claude, line C-13): HD masters of the body

Scope: image generation only. Write only into `level_generation/creatures/kr_bloomstag_claude/references_hd/`
(not its `antlers/` folder). No builds, no Meshy, no other files.

These are the modelling references for a 3D game creature: `00_three_quarter.png` goes to Meshy's Smart Topology to
make the mesh, the four others paint it. Kore has no native sprites: the bestiary painting is the authority. This is a
faithful high-definition reconstruction of the painted stag as a modelling reference, not a new design.

## Inputs (attached in this order)
1. `references_hd/concept_crop.png`: the Bloomstag in the bestiary painting (the authority: proportions, coat, moss,
   head). The grey human silhouette at the left edge is a size marker: do NOT draw it.
2. For 01 to 04: your selected `00_three_quarter.png`.

## The creature (from the painting), WITHOUT its antlers
A slender red-deer stag of a garden ship. **Draw it with NO antlers**: the blossom antlers are a separate model that
attaches later. On top of the head, where the antlers would grow, only two short rounded velvet PEDICLES (knobs about
as tall as an ear is wide), tan-brown. Long slim legs with dark grey-black cloven hooves, a deep chest, a short white
tail. Coat: pale cream to warm off-white, fine painterly fur, slightly shaggy; a long shaggy cream RUFF hanging from
the throat, neck and chest. A SADDLE OF MOSS over the shoulders, back and upper flanks: thick green and yellow-green
moss with a few tiny white and pink flowers in it, ragged at its edges. Head: a deer's head, warm fawn-tan face and
muzzle, dark nose, dark brown eyes, large ears held out sideways, pale inner ears.

## Pose and camera (the same stag in all five)
Standing square on all four legs, all four hooves visible and apart, legs straight, weight even; neck raised about 45
degrees and the head held level looking straight ahead (NOT tilted up as in the painting); tail down and clear of the
legs; mouth closed. Near-orthographic camera at chest height, slightly above; even, soft, neutral studio light; no cast
shadows (Meshy bakes light into the paint).

## Deliverables (1536x1024 landscape, transparent background, no floor, no shadow, no text, whole stag with margins)
| File | View |
|---|---|
| `00_three_quarter.png` | front three-quarter: the head at the image's RIGHT, the body turned about 35 degrees toward the camera (its right side and chest visible) - generate first, freeze |
| `01_front.png` | front (the face toward the camera, both front legs and the chest) |
| `02_back.png` | back (the rump and tail toward the camera) |
| `03_left.png` | its left side in pure profile (the head points to the image's LEFT) |
| `04_right.png` | its right side in pure profile (the head points to the image's RIGHT) |
Generate 00 first and freeze it; then 01 to 04 from 00 so all five show one stag with the same proportions, the same
moss saddle and the same ruff. At most one corrective regeneration per view.

## Do NOT
Draw antlers, branches or blossoms on the head (only the two short pedicles); a floor, grass or background colour; the
human silhouette; a saddle, harness, collar or ribbons; change the coat to brown; crop hooves, ears or tail.

## Per-image checks (before selecting each view)
No antlers, two short pedicles; four legs and four hooves visible, standing square; cream coat, shaggy cream ruff on
throat and chest, moss saddle over shoulders and back; head level; the whole stag inside the canvas; transparent
background; the same proportions as 00. In 03 the head points LEFT, in 04 RIGHT.

## Records
`generation_runs.json` (prompt, input paths and sha256, outputs, selected flag, reason) and
`selected_views_review.png` (the five selected views side by side with the concept crop).
