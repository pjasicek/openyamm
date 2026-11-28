# Codex brief: HD reference views for the Hive Queen's EGG SAC (hh_queen_eggsac), an immobile pulsing monster

Scope: image generation only. Write ONLY into `level_generation/creatures/hh_hive_queen_claude/references_hd/sac/`.
Do not edit any other file, do not run builds, do not call Meshy.

Attached inputs, in order:
1. `source/eggsac_crop.png`: crop of the boss room's concept painting: an egg sac in a niche between two bone tusks.
   IDENTITY authority for the egg sac only (an upright ovoid of dark red membrane with a raised diamond vein net,
   glowing inside, on a short stalk of roots). Ignore the tusks, the niche, the wall and the lava.
2. `source/concept_lineup.png`: MATERIAL authority (dark red-maroon flesh, purple-black faceted chitin, bone spikes).
3. (Phase 2 only) `references_hd/sac/00_three_quarter.png`, the frozen primary.

## Phases
- Phase 1: ONLY `00_three_quarter.png`, at most one corrective regeneration, then stop.
- Phase 2 (separate run, 00 as input 1): `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`.

## Deliverables
Transparent background, **1024 x 1536 portrait**, unresized, one object per image.
- `00_three_quarter.png`: front three-quarter, camera at the sac's mid-height, slightly above.
- `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`: orthographic views from front, back, its left and its
  right (the front is the side where the sac's vein net has a vertical seam / slit).
- `generation_runs.json` and, after phase 2, `selected_views_review.png`.

## Prompt content
TASK CONTEXT: FANTASY GAME CREATURE, 3D MODELLING REFERENCE: ONE complete object, centred, generous margins,
near-orthographic, transparent background, no floor, shadow, scenery or text, even soft neutral studio light, credible
fully 3D sculpt with sharp detail.

Identity: **the Queen's Egg Sac**, about 3.5 m tall, a living immobile egg sac of a demon hive queen:
- SAC (upper two thirds): an upright, slightly pointed ovoid (like a huge egg standing on its blunt end turned
  upward a little), its membrane translucent dark red-maroon flesh covered in a net of thick raised dark-purple veins in
  a DIAMOND / honeycomb pattern. Inside, through the membrane, a sickly YELLOW-GREEN light (bile glow, colour about
  RGB 200, 230, 60) glows from the core, strongest in the middle; three or four dark curled embryo shapes are faintly
  visible inside. On the front a vertical seam where the membrane is thinnest (it will burst there).
- STALK and ROOTS (lower third): the sac sits on a short thick stalk of twisted dark red flesh roots and purple-black
  chitin ribs, which splay outward at the bottom into five or six thick roots spreading on the ground (flat underside),
  with a few short bone spikes on the ribs.

Do NOT: add a face, eyes, mouth, legs, tentacles in the air, a second sac, the bone tusks or the niche; do not make the
glow leak outside the membrane; no slime, smoke, particles or floor; do not crop the roots or the top.

## Checks per image
One sac on one root stalk, whole object inside the frame, diamond vein net, yellow-green inner glow only inside,
roots spreading flat; transparent background; 1024 x 1536; phase 2 identical shape.
