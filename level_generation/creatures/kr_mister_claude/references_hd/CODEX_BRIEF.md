# The Mister (Kore, lane C, kr_mister_claude, line C-17): HD masters

Scope: image generation only. Write only into `level_generation/creatures/kr_mister_claude/references_hd/`. No builds,
no Meshy, no other files.

These are the modelling references for a 3D game creature: `00_three_quarter.png` goes to Meshy's Smart Topology to
make the mesh, the four others paint it. Kore has no native sprites: the bestiary painting is the authority. This is a
faithful high-definition reconstruction of the painted machine as a modelling reference, not a new design.

## Inputs (attached in this order)
1. `references_hd/concept_crop.png`: the Mister in the bestiary painting (the authority: shape, proportions,
   materials). The white mist jets under the nozzles are a spray effect: do NOT draw them.
2. `references_hd/family_ref.png`: the other Gardener machines of the same ship (palette and material family only).
3. For 01 to 04: your selected `00_three_quarter.png`.

## The machine (from the painting)
A small hovering garden machine of an Ancient nursery ship: a wide rounded DOME of bone-white ceramic plates with
rounded panel seams and thin inlaid lines, trailing a few strands of moss on top and down one side; on the dome's
front, low, ONE round glowing cyan eye (#5ee0e6) in a thick bronze rim. Under the dome a darker verdigris bronze band,
then a wide flat verdigris bronze RIM RING sticking out all round like a hat brim, then a shallow bronze underside. From
the underside hang FIVE bronze nozzle arms in a ring (one at the front centre under the eye, two at the sides, two
behind): each a short curved pipe ending in a small bell-shaped nozzle opening downward. Verdigris bronze with
brassy wear on the edges; the ceramic slightly stained, hairline cracks.

## Pose and camera (the same machine in all five)
Level, nozzles hanging straight down, the eye facing forward. Near-orthographic camera at the dome's mid height,
slightly above; even, soft, neutral studio light; no cast shadows (Meshy bakes light into the paint).

## Deliverables (1024x1024 square, transparent background, no floor, no shadow, no text, whole machine with margins)
| File | View |
|---|---|
| `00_three_quarter.png` | front three-quarter (its left side toward the camera, the eye toward the image's lower right) - generate first, freeze |
| `01_front.png` | front (the eye toward the camera) |
| `02_back.png` | back |
| `03_left.png` | its left side (the eye looks to the image's LEFT) |
| `04_right.png` | its right side (the eye looks to the image's RIGHT) |
Generate 00 first and freeze it; then 01 to 04 from 00 so all five show one machine with the same proportions.
At most one corrective regeneration per view.

## Do NOT
Draw the mist jets, a floor or a background colour; add legs, wheels, propellers, antennas, a second eye or extra
nozzles (exactly five); make it sci-fi greebled; crop the machine.

## Per-image checks (before selecting each view)
One cyan eye on the dome's front; exactly five bell nozzles hanging down in a ring; the flat bronze rim ring under the
dome; moss strands on top; the whole machine inside the canvas; transparent background; the same proportions as 00.

## Records
`generation_runs.json` (prompt, input paths and sha256, outputs, selected flag, reason) and
`selected_views_review.png` (the five selected views side by side with the concept crop).
