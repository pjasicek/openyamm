# The Islandback's meadow and canister (Kore, lane C, kr_islandback_claude, line C-27): HD masters

Scope: image generation only. Write only into `level_generation/creatures/kr_islandback_claude/references_hd/meadow/`,
`.../references_hd/canister/` and `generation_runs.json` in `references_hd/`. No builds, no Meshy, no other files.

These are modelling references for two RIGID PARTS that will be attached to the shell of an existing 3D giant turtle:
each part's `00_three_quarter.png` goes to Meshy's Smart Topology to make the part's mesh, the four others paint it.
The painting is the authority. Draw ONLY the part, alone, never the turtle.

## Inputs (attached in this order)
1. `references_hd/concept_crop.png`: the Islandback in the Lilymere (the authority: a turtle the size of a hill whose
   shell carries a grassy meadow with a small leafy tree, and a small white domed canister standing in the grass).
2. `references_hd/body_ref.png`: the 3D turtle the parts attach to (its domed shell's shape and colours only).

## Part 1: the meadow (`meadow/`)
A thick mat of turf shaped like a low dome cap, as if lifted off the top of a turtle's shell: its underside is a
shallow concave bowl (it sits on the shell), its top a gently domed meadow of moss and tall grass tufts with a few
small white and yellow flowers, ragged mossy edges hanging down a little all round, and one small leafy tree (a
young oak, a short twisting trunk and a round crown, about as tall as the cap is wide) rooted off-centre toward the
back, as in input 1. Fresh green grass and moss, warm brown earth at the frayed edges and roots. Chunky masses that
read at a distance; grass as clumps, not single blades.

## Part 2: the canister (`canister/`)
A small Ancient machine: an upright cylinder about one and a half times as tall as it is wide, with a dome on top and
a small finial, made of bone-white glazed ceramic with fine dark crazing and soft stains, thin verdigris bronze bands
round its base, its middle and the dome's rim, and one round signal-cyan (#5ee0e6) lens on its front, glowing. A
little moss on its foot. As the white domed object on the shell in input 1.

## Views (per part, 1024x1024 square, transparent background, no floor, no shadow, no text, the whole part with margins)
| File | View |
|---|---|
| `00_three_quarter.png` | front three-quarter, slightly from above (generate first, freeze) |
| `01_front.png` | from the front (meadow: the side toward the turtle's head; canister: its lens) |
| `02_back.png` | from behind |
| `03_left.png` | the part's left side (its front toward the image's left) |
| `04_right.png` | the part's right side (its front toward the image's right) |
Generate each part's 00 first and freeze it; then 01 to 04 from it so all five show one part with the same shape.
Near-orthographic camera, even soft neutral studio light, no cast shadows (Meshy bakes light into the paint). At most
one corrective regeneration per view.

## Do NOT
Draw any part of the turtle (no shell, head, flippers); add water, a stand, wire or base plate; change the colours;
crop the part.

## Records
`generation_runs.json` in references_hd/ (prompt, input paths and sha256, outputs, selected flag, reason) and one
`selected_views_review.png` per part folder.
