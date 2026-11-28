# Codex brief: HD reference views for the Hesper "Ganglion" (hh_ganglion)

Scope: image generation only. Write ONLY into `level_generation/creatures/hh_gullet_maw_claude/references_hd/ganglion/`.
Do not edit any other file, do not run builds, do not call Meshy.

Use your built-in image generation. Attached inputs, in order:
1. `source/gullet_iris_crop.png` — the dungeon's concept painting (the inside of a living burrower): MATERIAL
   authority for the glossy dark red-maroon flesh with purple veins and the pale bone spikes. It is a room, not the
   creature: ignore its layout.
2. `source/concept_lineup.png` — the Kreegan creature line-up: shared palette and materials (purple-black faceted
   chitin made of triangle facets, dark red flesh, bone spikes). Take only materials and colours.
3. (Phase 2 only) `references_hd/ganglion/00_three_quarter.png`, the frozen primary.

## Phases
- **Phase 1 (this run unless told otherwise): generate ONLY `00_three_quarter.png`.** At most one corrective
  regeneration. Then stop.
- **Phase 2 (separate run):** with 00 as input 1, generate `01_front.png`, `02_back.png`, `03_left.png`,
  `04_right.png`: the SAME object, SAME shape, SAME proportions. At most one corrective regeneration per view.

## Deliverables
Transparent background, **1024 x 1536 portrait** (the object is tall and thin), unresized returns:
- `00_three_quarter.png` — front three-quarter (turned about 35 degrees), camera at the height of the knot.
- `01_front.png` front; `02_back.png` back; `03_left.png` side view with its LEFT side nearest the camera (its
  front facing the image's LEFT edge); `04_right.png` side view with its RIGHT side nearest the camera (front facing
  the image's RIGHT edge). The front is the side with the largest, brightest bulge of the knot.
- `generation_runs.json` (id, prompt, inputs with sha256, output path, selected flag, reason, superseded runs) and,
  after phase 2, a `selected_views_review.png` contact sheet.

## Prompt content (adapt per view)
TASK CONTEXT — FANTASY GAME CREATURE, 3D MODELLING REFERENCE: a clean turnaround reference of ONE complete object,
centred, the whole height inside the frame with margins, near-orthographic camera, transparent background, no floor,
no ceiling, no shadow, no scenery, no text, no glow halo, mist or particles outside the object. Even soft neutral
studio light (no dramatic or rim light). Credible fully three-dimensional sculpt, semi-realistic game materials,
sharp fine detail.

Identity: **a Ganglion**, a living NERVE KNOT that hangs from the roof of a chamber inside a giant organism and
keeps a monster's shield alive. It is a vertical column, from bottom to top:
1. ROOTS (bottom 10 %): five or six thick root-like nerve tendrils spreading outward on the ground in a star, tapering
   to points, dark red flesh with purple veins (they grow into the floor; the bottom is flat).
2. LOWER STALK (to about a third of the height): three or four twisted fleshy nerve cords rising from the roots and
   braiding together, about a forearm thick each.
3. THE KNOT (about one third to one half of the height): a big swollen, lumpy, roughly egg-shaped nerve ganglion (a little wider than it is tall), made of bulging translucent VIOLET-MAGENTA nerve tissue with darker purple veins over it, glowing from within
   in violet-magenta (the glow stays inside the tissue), held in a cage of three or four PURPLE-BLACK FACETED CHITIN
   bands/clamps (triangle-tiled as in input 2) with a few short bone-coloured spikes. The front bulge is the biggest
   and brightest.
4. UPPER CORDS (from the knot to the top): four or five THICK NERVE CORDS rising straight up and slightly apart,
   dark red-maroon sheathed nerve with violet glowing streaks along them and a few chitin rings, continuing past the
   top edge of the object's frame in reality (here: ending in flat cut tops at the top margin, as if entering a
   ceiling). The cords are separated by visible air gaps.
Proportions: total height about 4 times the knot's width; the knot spans about 30 % to 50 % of the height from the
bottom (its centre at about 40 %).

Do NOT: add eyes, mouths, limbs, armour other than the chitin bands, weapons; do not make it a tree or a plant
(it is flesh and nerve); do not change the colours (dark red-maroon flesh, purple veins, violet-magenta glowing knot,
purple-black faceted chitin, bone spikes); do not crop the roots or the cord tops; no slime, no dripping, no smoke.

## Checks per image (re-run before selecting)
Whole object inside the frame; roots in a star at the bottom; one big violet-magenta knot at about 40 % height in a
chitin cage; four or five separate cords rising to flat tops; transparent background; 1024 x 1536; in phase 2 the same
shape and proportions as the primary; correct facing in 03/04.
