# The Hung Hive (Kore, a hanging honeycomb lantern): HD masters (lane C, kr_hung_hive_actor_claude, line C-03)

Scope: image generation only. Write only into `level_generation/creatures/kr_hung_hive_actor_claude/references_hd/`.
No builds, no Meshy, no other files.

These are paint references for an existing, finished 3D game model: the SHAPE is fixed and must be copied exactly from
the clay guides; only materials and colours are added. Meshy will project these images onto the mesh from the same
cameras, so silhouette, proportions, part positions and camera must match the clay guide of each view exactly.

## Inputs (attached in this order)
1. `references_hd/guides/clay_three_quarter.png`: clay guide, three-quarter view (camera for 00).
2. `references_hd/guides/clay_front.png`: front (01). 3. `references_hd/guides/clay_back.png`: back (02).
4. `references_hd/guides/clay_left.png`: left side (03). 5. `references_hd/guides/clay_right.png`: right side (04).
   The object is round, so the views differ only in where the six ribs fall: copy the ribs exactly from each guide.
6. `references_hd/concept_crop.png`: one of the Apiary's comb spires from the world painting: the authority for the
   LOOK (amber honeycomb held in bone-white ceramic frames). Its shape differs; copy only its surfaces.
7. `references_hd/paint_ref.png`: the whole Apiary painting, for palette and mood only.

## The object
A hive the tending machines of an Ancient nursery ship hang from the boughs of their orchards: an egg-shaped lantern of
honeycomb, about 1.6 m tall. Parts, as in the clay guides: the egg-shaped body; six slim ribs running from the cap to
the tip over the body; a domed cap at the top; a small pointed finial at the bottom tip; a short stalk and a ring at
the very top (it hangs from that ring).

## Look (from the comb spire)
- The body between the ribs: a honeycomb of regular hexagonal wax cells, warm amber to honey-gold, slightly
  translucent-looking and glowing from inside (brighter amber cell centres, darker cell walls), as on the spire.
  Hexagons about 9 to 10 cells across the widest part of the body seen from one side; no bees.
- The six ribs, the cap and the finial: smooth bone-white to cream ceramic, rounded, with a few hairline cracks and soft
  grey-brown stains; a little green moss on the cap.
- The stalk and the ring: verdigris bronze (blue-green patina over brown bronze).
Even, soft, neutral studio light; no dramatic light, no cast shadows (Meshy bakes light into the paint). Crisp
hand-painted game-texture detail.

## Deliverables (1024x1024, transparent background, no floor, no shadow, no text, the whole object with margins)
| File | View | Camera |
|---|---|---|
| `00_three_quarter.png` | three-quarter | exactly clay guide 1 |
| `01_front.png` | front | clay guide 2 |
| `02_back.png` | back | clay guide 3 |
| `03_left.png` | left side | clay guide 4 |
| `04_right.png` | right side | clay guide 5 |
Generate 00 first and freeze it; then each other view from its clay guide plus your 00, so all five show one hive.
At most one corrective regeneration per view.

## Do NOT
Change the silhouette; add or remove ribs or parts; add bees, honey drips, flowers, branches, ropes, text, floors or
effects outside the object; crop any part; use a background colour.

## Per-image checks (before selecting each view)
The silhouette overlays its clay guide; the ribs where the guide has them; hexagon cells between the ribs; transparent
background.

## Records
`generation_runs.json` (prompt, input paths and sha256, outputs, selected flag, reason) and
`selected_views_review.png` (the five selected views next to their clay guides).
