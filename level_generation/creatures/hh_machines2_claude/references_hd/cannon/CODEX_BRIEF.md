# Great Cannon (huge Kreegan siege cannon on a turntable): hellworld HD masters (lane V-C2, hh_machines2_claude)

Scope: image generation only. Write only into `level_generation/creatures/hh_machines2_claude/references_hd/cannon/`.
No builds, no Meshy, no other files.

This is a repaint reference for an existing, accepted 3D game model: the SHAPE is fixed and must be copied exactly from
the clay guides; only the materials and colours are new. Meshy will project these images onto the existing mesh from
the same cameras, so silhouette, proportions, part positions and camera must match the clay guide of each view.

## Inputs (attached in this order)
1. `level_generation/creatures/hh_machines2_claude/references_hd/cannon/guides/clay_three_quarter.png`: clay guide, three-quarter view (camera for 00).
2. `level_generation/creatures/hh_machines2_claude/references_hd/cannon/guides/clay_front.png`: front (01). 3. `level_generation/creatures/hh_machines2_claude/references_hd/cannon/guides/clay_back.png`: back (02). 4. `level_generation/creatures/hh_machines2_claude/references_hd/cannon/guides/clay_left.png`: creature's left side (03).
5. `level_generation/creatures/hh_machines2_claude/references_hd/cannon/guides/clay_right.png`: creature's right side (04). Green clay faces are the glowing parts.
6. `level_generation/creatures/hes_ion_cannon_codex/references_hd/00_three_quarter.png`: the old accepted illustration of this machine: mechanical detail only (panel lines, bolts, part
   shapes). Its colours (ivory porcelain, gold, violet, blue) are the OLD look and must NOT be used.
7. `level_generation/projects/hesper_hive/concept/map2/art/l08_gun_ridges.webp`: the world painting: palette and material mood only.

## Look
Kreegan hellworld war machine (Hesper, a demon hive planet; style of Might and Magic VI's Kreegan hive): armour and housing plates of near-black chitin with a deep purple cast (glossy, faintly veined, worn edges lighter purple-grey), structural spikes, fins, horns and barrel sleeves of worn dead bone (warm ivory to tan, cracked, darker in recesses), joints and cables of dark maroon sinew/flesh tubes, small blackened iron fittings. This is the gilded elite of the machines: the long slab head and barrel sleeves are pale bone plates with tarnished antique-gold trims and rivets; the six backswept fins are bone; the yoke, turntable base and under-structure are near-black purple chitin; the capacitor pods, the four barrel rings, the breech core and the muzzle crown are glass that glows Kreegan reactor green (#9cff3a core). No violet glow.
Even, soft, neutral studio light from the front-top; no dramatic light, no coloured rim light, no cast shadows (Meshy
bakes light into the paint). Crisp hand-painted game-texture detail: panel seams, scratches, chitin veining, bone cracks.

## Deliverables (1024x1024, transparent background, no floor, no shadow, no text, whole machine with margins)
| File | View | Camera |
|---|---|---|
| `00_three_quarter.png` | front three-quarter | exactly the clay guide 1 |
| `01_front.png` | front | clay guide 2 |
| `02_back.png` | back | clay guide 3 |
| `03_left.png` | its left side | clay guide 4 |
| `04_right.png` | its right side | clay guide 5 |
Generate 00 first and freeze it; then each other view from its clay guide plus 00, so all five show one machine.

## Do NOT
Change the silhouette, add or remove parts, add weapons, banners, glyphs, text, floors, effects or lightning bolts outside
the body, use gold except where the look says so, use violet glow except where the look says so, crop any part.

## Per-image checks (re-run before selecting each view)
Silhouette overlays its clay guide; asymmetric parts on the same side as in the guide; glowing parts where the guide
is green; transparent background.

## Records
`generation_runs.json` (prompt, input paths and sha256, outputs, selected flag, reason) and `selected_views_review.png`
(the five selected views next to their clay guides).
