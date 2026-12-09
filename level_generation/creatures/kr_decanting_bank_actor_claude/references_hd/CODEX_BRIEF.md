# The Decanting Bank (Kore prop-actor, a nursery cabinet of the Ancients): HD masters (lane C, kr_decanting_bank_actor_claude, line C-20)

Scope: image generation only. Write only into `level_generation/creatures/kr_decanting_bank_actor_claude/references_hd/`.
No builds, no Meshy, no other files.

These are paint references for an existing, finished 3D game model: the SHAPE is fixed and must be copied exactly from
the clay guides; only materials and colours are added. Meshy will project these images onto the mesh from the same
cameras, so silhouette, proportions, part positions and camera must match the clay guide of each view exactly.

## Inputs (attached in this order)
1. `references_hd/guides/clay_three_quarter.png`: clay guide, front three-quarter view (camera for 00).
2. `references_hd/guides/clay_front.png`: front (01).
3. `references_hd/guides/clay_back.png`: back (02).
4. `references_hd/guides/clay_left.png`: the cabinet's LEFT side (03).
5. `references_hd/guides/clay_right.png`: the cabinet's RIGHT side (04).
   The glowing disc between the two rows of windows is the cabinet's eye; the glowing slits on the side columns are
   signal lights.
6. `references_hd/concept_crop.png`: the concept painting of this cabinet (the authority for the LOOK: materials,
   colours, wear, the young creatures in the windows). Its shape and camera differ; copy only its surfaces.
7. `references_hd/p04_crop.png`: a painting of the same nursery machines in a field, for the warm amber light inside
   the glass, the ivy and the mood only.

## The cabinet
A squat ceramic nursery cabinet: a plinth, a box body with rounded side columns, a cornice and a low crown with a
bronze pipe on top; six domed glass windows in two rows of three on the front, each in a raised ring frame; a shelf
band between the rows with the round eye in its middle; a small bronze plaque under the lower middle window; the
back and sides are plain ceramic panels.

## Look (from the concept painting)
- The cabinet: bone-white to cream glazed ceramic, smooth rounded panels with fine dark crazing and soft grey-brown
  stains, worn edges; thin verdigris bronze trims on the window rings, the shelf band, the cornice edge and the plaque.
- The pipe on the crown and the plaque: verdigris bronze, blue-green patina over brown bronze, brighter on edges.
- The six domed windows: clear pale glass lit warm amber from inside; behind each a small young creature curled
  asleep on straw, seen softly through the glass (left to right, top row: a spotted fawn, a white foal, a small griffin
  chick; bottom row: a striped bee larva, a pink mantis nymph, a pale lizard hatchling), painted onto the dome
  surface with soft glass highlights.
- The eye and the side lights: glowing signal cyan (#5ee0e6) with a brighter centre.
- Ivy and moss: a little trailing ivy along the cornice and down one column, moss in the plinth's corners; restrained.
Natural, restrained colours: bone, cream, verdigris, amber glass, straw gold, ivy green. No red, no neon, no chrome.
Even, soft, neutral studio light from the front-top; no dramatic light, no coloured rim light, no cast shadows (Meshy
bakes light into the paint). Crisp hand-painted game-texture detail: crazing, seams, scratches, patina, glass.

## Deliverables (1024x1024, transparent background, no floor, no shadow, no text, the whole cabinet with margins)
| File | View | Camera |
|---|---|---|
| `00_three_quarter.png` | front three-quarter | exactly clay guide 1 |
| `01_front.png` | front | clay guide 2 |
| `02_back.png` | back | clay guide 3 |
| `03_left.png` | its left side | clay guide 4 |
| `04_right.png` | its right side | clay guide 5 |
Generate 00 first and freeze it; then each other view from its clay guide plus your 00, so all five show one cabinet.
At most one corrective regeneration per view.

## Do NOT
Change the silhouette; add or remove parts (exactly six windows, one eye); add vines or leaves outside the clay
silhouette, tubes, rails, extra machines, text, floors or effects; crop any part; use a background.

## Per-image checks (before selecting each view)
The silhouette overlays its clay guide; six windows where the guide has them, each with a creature behind amber
glass; the eye cyan and where the guide's glowing disc is; transparent background.

## Records
`generation_runs.json` (prompt, input paths and sha256, outputs, selected flag, reason) and
`selected_views_review.png` (the five selected views next to their clay guides).
