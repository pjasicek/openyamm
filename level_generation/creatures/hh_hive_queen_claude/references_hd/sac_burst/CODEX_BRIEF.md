# Codex brief: HD reference views for the Hive Queen's egg sac AFTER IT BURST (hh_queen_eggsac_burst), the dead husk

Scope: image generation only. Write ONLY into `level_generation/creatures/hh_hive_queen_claude/references_hd/sac_burst/`.
Do not edit any other file, do not run builds, do not call Meshy.

Attached inputs, in order:
1. `references_hd/sac/00_three_quarter.png`: the INTACT egg sac (frozen design): identity authority for the stalk,
   the roots, the membrane material, the vein net and the size. In phase 2 also the camera of each view:
   `references_hd/sac/01_front.png` ... `04_right.png` (inputs 2-5, phase 2 only).
2. `source/concept_lineup.png`: material authority (dark red flesh, purple-black faceted chitin, bone spikes).

## Phases
- Phase 1: ONLY `00_three_quarter.png` (same camera as the intact 00), at most one corrective regeneration, then stop.
- Phase 2 (separate run, the new 00 as input 1): `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`, each
  with the same camera as the intact sac's view of the same name.

## Deliverables
Transparent background, **1024 x 1536 portrait**, unresized, one object per image, the same scale in frame as the
intact sac's views. `generation_runs.json` and, after phase 2, `selected_views_review.png`.

## Prompt content
TASK CONTEXT: FANTASY GAME CREATURE CORPSE, 3D MODELLING REFERENCE: ONE complete object, centred, near-orthographic,
transparent background, no floor, shadow, scenery or text, even soft neutral studio light, sharp detail.

Identity: **the same egg sac after it has BURST and died**: the same root stalk and spreading roots, unchanged; the sac
on top has split open from its front seam and from the top into five or six ragged membrane PETALS that peel outward
and droop down over the stalk like a burst flower bulb; the sac is now only about half its former height (the whole
object about 2.5 m tall); inside it is EMPTY: a wet dark-red and charred black hollow with torn membrane strands, no
eggs, no embryos; the vein net is dull dark grey-purple with NO glow anywhere; a little dark ichor glistens on the
inner faces. Clearly dead and drained.

Do NOT: add glow, eggs, embryos, creatures, a face, slime strings, smoke or a floor; do not change the stalk or roots;
do not crop.

## Checks per image
Same stalk and roots as the intact sac; ragged peeled petals; empty dark hollow; no glow; transparent background;
1024 x 1536; phase 2 identical shape.
