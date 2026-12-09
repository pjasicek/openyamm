# The Sower (Kore Gardener, a seed-bowl tripod): HD masters (lane C, kr_sower_claude, line C-14)

Scope: image generation only. Write only into `level_generation/creatures/kr_sower_claude/references_hd/`. No builds,
no Meshy, no other files.

These are paint references for an existing, finished 3D game model: the SHAPE is fixed and must be copied exactly from
the clay guides; only materials and colours are added. Meshy will project these images onto the mesh from the same
cameras, so silhouette, proportions, part positions and camera must match the clay guide of each view exactly.

## Inputs (attached in this order)
1. `references_hd/guides/clay_three_quarter.png`: clay guide, front three-quarter view (camera for 00).
2. `references_hd/guides/clay_front.png`: front (01).
3. `references_hd/guides/clay_back.png`: back (02).
4. `references_hd/guides/clay_left.png`: the machine's LEFT side (03). Its eye faces the image's LEFT in this view.
5. `references_hd/guides/clay_right.png`: the machine's RIGHT side (04). Its eye faces the image's RIGHT here.
   The glowing disc in the clay guides is the eye lens.
6. `references_hd/concept_crop.png`: the concept painting of this machine (the authority for the LOOK: materials,
   colours, wear). Its camera differs; copy only its surfaces.
7. `references_hd/paint_ref.png`: the whole bestiary painting of the Gardener machines, for palette and mood only.

## The machine
A Gardener of an Ancient nursery ship that sows seed: a ceramic ball body on three legs with a wide seed bowl on top.
Parts, as in the clay guides: the round body with one big round eye lens in its front inside a thick bronze rim; under
the body a dark bronze cluster of works with three ball joints where the legs attach; three legs, each a curved upper
plate from its hip ball to a knee ball and a long lower plate down to a small pointed foot tip; a stacked bronze collar
on top of the body; on it a wide open ceramic bowl heaped with seeds.

## Look (from the concept painting)
- Body, leg plates and the bowl's outside: bone-white to cream glazed ceramic with fine dark crack lines like old
  glaze crazing, rounded panel seams, soft grey-brown stains; green moss and lichen in patches on the body's top and
  thick moss DRAPED over the bowl's rim and down its sides (painted onto the surface, as in the concept).
- The eye rim, the collar, the works under the body, the hip and knee balls and the foot tips: verdigris bronze, blue-
  green patina over brown bronze, worn brighter on edges.
- The seeds in the bowl: a heap of plump brown seeds and nuts, warm umber and tan.
- The eye lens: glowing signal cyan (#5ee0e6) with a brighter centre.
- Natural, restrained colours: bone, cream, verdigris, moss green, seed brown. No gold, no red, no neon, no chrome.
Even, soft, neutral studio light from the front-top; no dramatic light, no coloured rim light, no cast shadows (Meshy
bakes light into the paint). Crisp hand-painted game-texture detail: crazing, seams, scratches, patina, moss.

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
Change the silhouette; add or remove parts (exactly three legs, one eye); add hanging strands outside the clay
silhouette, vines, flowers, weapons, text, floors or effects; make the bowl bigger; crop any part; use a background.

## Per-image checks (before selecting each view)
The silhouette overlays its clay guide; three legs where the guide has them; the eye lens cyan and where the guide's
glowing disc is; seeds heaped in the bowl; transparent background.

## Records
`generation_runs.json` (prompt, input paths and sha256, outputs, selected flag, reason) and
`selected_views_review.png` (the five selected views next to their clay guides).
