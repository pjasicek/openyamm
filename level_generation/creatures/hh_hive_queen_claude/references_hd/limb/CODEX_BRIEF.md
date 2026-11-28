# Codex brief: HD reference views for ONE scythe limb of the Hive Queen (hh_hive_queen limb)

Scope: image generation only. Write ONLY into `level_generation/creatures/hh_hive_queen_claude/references_hd/limb/`.
Do not edit any other file, do not run builds, do not call Meshy.

Attached inputs, in order:
1. `source/queen_crop.png`: the boss's concept painting. IDENTITY authority for the long jointed SCYTHE LIMBS that fan
   out from her back (dark purple-black chitin segments, a bone-coloured curved scythe blade at the end). Take ONE of
   those limbs only; ignore the woman, the egg sac and the room.
2. `source/concept_lineup.png`: MATERIAL authority (purple-black chitin with sharp triangular facets, dark red flesh in
   the joints, bone-coloured blades and spikes). Ignore all anatomy.
3. (Phase 2 only) `references_hd/limb/00_three_quarter.png`, the frozen primary.

## Phases
- Phase 1: ONLY `00_three_quarter.png`, at most one corrective regeneration, then stop.
- Phase 2 (separate run, 00 as input 1): `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`.

## Deliverables
Transparent background, **1536 x 1024 landscape**, unresized, one object per image. The limb lies HORIZONTALLY across
the frame, its root (shoulder end) at the image's LEFT, the scythe tip at the RIGHT.
- `00_three_quarter.png`: seen from the side and a little above and in front (about 30 degrees), so its outer face and
  its top are both visible.
- `01_front.png`: looking along the limb from its root end (end-on: the shoulder socket ball in front, the blade
  behind); `02_back.png`: end-on from the tip end; `03_left.png`: pure side view of its OUTER face (root left, tip
  right); `04_right.png`: pure side view of its INNER face (root right, tip left).
- `generation_runs.json` and, after phase 2, `selected_views_review.png`.

## Prompt content
TASK CONTEXT: FANTASY GAME BOSS BODY PART, 3D MODELLING REFERENCE: ONE complete object, centred, generous margins,
near-orthographic, transparent background, no floor, shadow, scenery or text, even soft neutral studio light, credible
fully 3D sculpt with sharp detail.

Identity: ONE giant insectile **scythe limb** of a demon queen, about 9 m long, made of exactly THREE straight
segments joined end to end with a slight bend at each joint (an open, gentle zigzag, almost straight):
- ROOT: a rounded chitin ball joint (the shoulder end), about as thick as the first segment.
- SEGMENT 1 (upper, about 40 % of the length): thick, slightly tapering, a hexagonal-section tube of overlapping
  purple-black faceted chitin plates, a row of short bone spikes along its top edge.
- JOINT 1: a knobby knuckle with dark red flesh visible between the chitin rings.
- SEGMENT 2 (fore, about 35 %): thinner, the same chitin plates, three short bone spikes on top.
- JOINT 2 and BLADE (about 25 %): a huge curved bone-coloured SCYTHE blade grows from the end of segment 2, curving
  DOWNWARD and back like a mantis claw / crescent, with a sharp cutting edge on its inner (concave) side and a ridged
  back; base of the blade sheathed in a chitin collar.
- Thickness: segment 1 about one tenth of the length at the root.

Do NOT: add a body, hands, fingers, more segments or more blades, wings, membranes, flesh drapes; do not cross the
blade over the segments; do not crop the root or the blade tip; no glow, slime, smoke or floor.

## Checks per image
Exactly one limb, root ball + two chitin segments + one curved bone blade; whole object inside the frame; correct
orientation per view (root left in 00 and 03); transparent background; 1536 x 1024; phase 2 identical shape.
