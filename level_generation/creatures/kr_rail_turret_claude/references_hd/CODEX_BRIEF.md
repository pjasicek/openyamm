# The Hatch Warden's gun pod (Kore, lane C, kr_rail_turret_claude, line C-08): HD masters

Scope: image generation only. Write only into `level_generation/creatures/kr_rail_turret_claude/references_hd/`. No
builds, no Meshy, no other files.

These are the modelling references for a 3D game creature: `00_three_quarter.png` goes to Meshy's Smart Topology to
make the mesh, the four others paint it. Kore has no native sprites: the room painting is the authority. This is a
faithful high-definition reconstruction of the painted turret as a modelling reference, not a new design.

## Inputs (attached in this order)
1. `references_hd/concept_crop.png`: the turret pod in the room painting (the authority: shape, proportions,
   materials). Ignore the floor, the frost on the floor and the cyan light beam crossing it.
2. `references_hd/concept_mast.png`: the same turret with its mast rising to the ceiling rail (only to show how the
   mast meets the top of the pod; do NOT draw the mast or the rail).
3. `references_hd/family_ref.png`: the Gardener machines of the same ship (palette and material family only).
4. For 01 to 04: your selected `00_three_quarter.png`.

## The machine (from the painting)
A squat, rounded gun pod of an Ancient nursery ship, standing on the floor, about as tall as it is wide: a domed
bone-white ceramic-metal shell with rounded panel seams and thin inlaid lines, a darker verdigris bronze base ring
with feet around its foot, a short round bronze collar on top where a mast would attach (the collar only, cut flat).
On its front: ONE round glowing cyan eye (#5ee0e6) in a bronze rim, and below-right of it TWIN SHORT bronze barrels
side by side, pointing straight forward out of a small rounded bronze mantle. Light frost and soft grey stains on
the shell, hairline cracks; no moss.

## Pose and camera (the same pod in all five)
Barrels level and pointing straight forward. Near-orthographic camera at the pod's mid height, slightly above; even,
soft, neutral studio light; no cast shadows (Meshy bakes light into the paint).

## Deliverables (1024x1024 square, transparent background, no floor, no shadow, no text, whole pod with margins)
| File | View |
|---|---|
| `00_three_quarter.png` | front three-quarter (its left side toward the camera, barrels pointing toward the image's lower right) - generate first, freeze |
| `01_front.png` | front (barrels toward the camera) |
| `02_back.png` | back |
| `03_left.png` | its left side (the barrels point to the image's LEFT) |
| `04_right.png` | its right side (the barrels point to the image's RIGHT) |
Generate 00 first and freeze it; then 01 to 04 from 00 so all five show one pod with the same proportions.
At most one corrective regeneration per view.

## Do NOT
Draw the mast, the rail, the cyan beam or the floor; add legs, wheels, antennas, extra barrels or a second eye; make
it military or sci-fi greebled; crop the pod; use a background colour.

## Per-image checks (before selecting each view)
One cyan eye; exactly two short barrels side by side; the bronze base ring and the top collar; the whole pod inside
the canvas; transparent background; the same proportions as 00.

## Records
`generation_runs.json` (prompt, input paths and sha256, outputs, selected flag, reason) and
`selected_views_review.png` (the five selected views side by side with the concept crop).
