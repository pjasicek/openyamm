# The Pruner (Kore Gardener, a flying shear drone): HD masters (lane C, kr_pruner_claude, line C-02)

Scope: image generation only. Write only into `level_generation/creatures/kr_pruner_claude/references_hd/`. No builds,
no Meshy, no other files.

These are paint references for an existing, finished 3D game model: the SHAPE is fixed and must be copied exactly from
the clay guides; only materials and colours are added. Meshy will project these images onto the mesh from the same
cameras, so silhouette, proportions, part positions and camera must match the clay guide of each view exactly.

## Inputs (attached in this order)
1. `references_hd/guides/clay_three_quarter.png`: clay guide, front three-quarter view (camera for 00).
2. `references_hd/guides/clay_front.png`: front (01).
3. `references_hd/guides/clay_back.png`: back (02).
4. `references_hd/guides/clay_left.png`: the drone's LEFT side (03). The drone faces the image's LEFT in this view.
5. `references_hd/guides/clay_right.png`: the drone's RIGHT side (04). The drone faces the image's RIGHT here.
   The glowing disc in the clay guides is the eye lens.
6. `references_hd/concept_crop.png`: the concept painting of this drone (the authority for the LOOK: materials, colours,
   wear). Its pose and camera differ; copy only its surfaces.
7. `references_hd/paint_ref.png`: the whole bestiary painting of the Gardener machines, for palette and mood only.

## The machine
A Gardener of an Ancient nursery ship: a calm, tidy tending machine, overgrown after a thousand years. Parts, as in the
clay guides: a rounded barrel hull with a hood (cowl) over its front top; one round eye lens in the front face inside a
brass rim, a small brass knob under it; two long leaf-shaped wings on top, swept back; a leaf fin under the tail; a
small ring under the belly; a strut under the nose holding a hub with two curved secateur blades.

## Look (from the concept painting)
- Hull, cowl, wings and tail fin: smooth bone-white to cream ceramic-metal with rounded edges and a few thin inlaid
  panel lines; aged: hairline cracks, soft grey-brown stains in recesses, small patches of green moss and lichen on
  the top of the hull and cowl and at the wing roots (moss lies flat on the surface: painted, not hanging strands).
- The blades, the strut, the hub, the eye rim, the nose knob and the belly ring: verdigris bronze, blue-green patina
  over brown bronze, worn brighter on the blades' edges.
- The eye lens: glowing signal cyan (#5ee0e6) with a brighter centre.
- Natural, restrained colours: bone, cream, verdigris, moss green. No gold, no red, no neon, no glossy chrome.
Even, soft, neutral studio light from the front-top; no dramatic light, no coloured rim light, no cast shadows (Meshy
bakes light into the paint). Crisp hand-painted game-texture detail: panel seams, scratches, patina, small moss.

## Deliverables (1024x1024, transparent background, no floor, no shadow, no text, the whole drone with margins)
| File | View | Camera |
|---|---|---|
| `00_three_quarter.png` | front three-quarter | exactly clay guide 1 |
| `01_front.png` | front | clay guide 2 |
| `02_back.png` | back | clay guide 3 |
| `03_left.png` | its left side (faces image left) | clay guide 4 |
| `04_right.png` | its right side (faces image right) | clay guide 5 |
Generate 00 first and freeze it; then each other view from its clay guide plus your 00, so all five show one machine.
At most one corrective regeneration per view.

## Do NOT
Change the silhouette; add or remove parts; add hanging moss strands, vines, flowers, weapons, text, glyphs, floors or
effects outside the body; make the blades longer or the wings bigger; crop any part; use a background colour.

## Per-image checks (before selecting each view)
The silhouette overlays its clay guide; wings, blades and fin where the guide has them; the eye lens cyan and where the
guide's glowing disc is; transparent background.

## Records
`generation_runs.json` (prompt, input paths and sha256, outputs, selected flag, reason) and
`selected_views_review.png` (the five selected views next to their clay guides).
