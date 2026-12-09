# The Archivist (Kore boss, a hanging filing machine): HD masters (lane C, kr_archivist_claude, line C-10)

Scope: image generation only. Write only into `level_generation/creatures/kr_archivist_claude/references_hd/`. No
builds, no Meshy, no other files.

These are paint references for an existing, finished 3D game model: the SHAPE is fixed and must be copied exactly from
the clay guides; only materials and colours are added. Meshy will project these images onto the mesh from the same
cameras, so silhouette, proportions, part positions and camera must match the clay guide of each view exactly.

## Inputs (attached in this order)
1. `references_hd/guides/clay_three_quarter.png`: clay guide, front three-quarter view (camera for 00).
2. `references_hd/guides/clay_front.png`: front (01).
3. `references_hd/guides/clay_back.png`: back (02).
4. `references_hd/guides/clay_left.png`: the machine's LEFT side (03). Its eye faces the image's LEFT in this view.
5. `references_hd/guides/clay_right.png`: the machine's RIGHT side (04). Its eye faces the image's RIGHT here.
   The glowing disc on the dome is the eye lens; the glowing capsule in the neck is a lantern light.
6. `references_hd/concept_crop.png`: the concept painting of this machine (the authority for the LOOK: materials,
   colours, wear). Its camera differs; copy only its surfaces.
7. `references_hd/paint_ref.png`: the whole bestiary painting of the Warden machines, for palette and mood only.

## The machine
A filing machine of an Ancient nursery ship that hangs from a ceiling rail: a thin bronze hanger rod rises out of the
top of the picture; under it a small bronze lantern neck (two rings, four struts, a glowing cyan core); a squat
mushroom-cap dome with one round eye lens in its front inside a bronze rim; under the dome a bronze hub; seven
two-segment bronze arms with ball joints radiate from the hub, and each holds a hanging glass seed tube with bronze
caps at both ends.

## Look (from the concept painting)
- The dome: bone-white to cream glazed ceramic, smooth with rounded panel seams, fine dark crazing, soft grey-brown
  stains; a thin bronze band at its rim.
- The hanger, lantern neck, hub, arms, ball joints, the tubes' caps and the eye rim: verdigris bronze, blue-green
  patina over brown bronze, worn brighter on edges.
- The tubes: pale greenish clear glass, each showing seeds and small sprouts inside (golden seeds heaped in the lower
  part, a green sprout in some), with soft highlights; painted onto the tube surface.
- The eye lens and the lantern core: glowing signal cyan (#5ee0e6) with a brighter centre.
- A little moss on the dome's top and on the hub. Natural, restrained colours: bone, cream, verdigris, glass green,
  seed gold, moss. No red, no neon, no chrome.
Even, soft, neutral studio light from the front-top; no dramatic light, no coloured rim light, no cast shadows (Meshy
bakes light into the paint). Crisp hand-painted game-texture detail: crazing, seams, scratches, patina, glass.

## Deliverables (1024x1024, transparent background, no floor, no shadow, no text, the whole machine with margins)
| File | View | Camera |
|---|---|---|
| `00_three_quarter.png` | front three-quarter | exactly clay guide 1 |
| `01_front.png` | front | clay guide 2 |
| `02_back.png` | back | clay guide 3 |
| `03_left.png` | its left side (eye faces image left) | clay guide 4 |
| `04_right.png` | its right side (eye faces image right) | clay guide 5 |
Generate 00 first and freeze it; then each other view from its clay guide plus your 00, so all five show one machine.
At most one corrective regeneration per view.

## Do NOT
Change the silhouette; add or remove parts (exactly seven arms and seven tubes, one eye); add vines, hanging strands
outside the clay silhouette, rails, trolleys, weapons, text, floors or effects; crop any part except the hanger rod
leaving the top edge; use a background.

## Per-image checks (before selecting each view)
The silhouette overlays its clay guide; seven arms and tubes where the guide has them; the eye lens cyan and where the
guide's glowing disc is; the tubes read as glass with seeds; transparent background.

## Records
`generation_runs.json` (prompt, input paths and sha256, outputs, selected flag, reason) and
`selected_views_review.png` (the five selected views next to their clay guides).
