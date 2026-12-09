# The Pheasant Griffin's tail fan and crest (Kore, lane C, kr_griffin_claude, line C-11): HD masters

Scope: image generation only. Write only into `level_generation/creatures/kr_griffin_claude/references_hd/tail/` and
`.../references_hd/crest/`. No builds, no Meshy, no other files.

These are modelling references for two RIGID PARTS that will be attached to an existing 3D griffin body (its lion tail
and its head): each part's `00_three_quarter.png` goes to Meshy's Smart Topology to make the part's mesh, the four
others paint it. Kore has no native sprites: the bestiary painting is the authority. Draw ONLY the part, alone, never
the griffin.

## Inputs (attached in this order)
1. `references_hd/concept_crop.png`: the Pheasant Griffin in the bestiary painting (the authority: the long barred
   pheasant tail sweeping down behind it, and the spiky red-gold crest on its head).
2. `references_hd/body_ref.png`: the 3D body the parts attach to (its colours and scale only; ignore its own small tail
   tuft and its bare head top).

## Part 1: the tail fan (`tail/`)
A long pheasant tail: about nine long narrow tail feathers springing from one short root, fanned slightly (spreading
about 25 degrees) and curving gently downward toward the tips, the longest in the middle about four times the root's
width... long and tapering. Feathers russet-orange to golden ochre with regular dark brown-black bars across them and
pale cream edges, as in input 1. The root end is a compact rounded clump of short coverts where it would meet the
body. Seen with the root at the image's left and the tips sweeping to the right and down.

## Part 2: the crest (`crest/`)
The head crest alone: a small fan of about seven stiff, slightly curved spiky feathers rising up and back from one
narrow base strip, red at the tips shading to gold and cream at the base, as on the head in input 1. Compact; its base
is a short curved strip that would sit on top of a bird's head (no head drawn).

## Views (per part, 1024x1024 square, transparent background, no floor, no shadow, no text, the whole part with margins)
| File | View |
|---|---|
| `00_three_quarter.png` | three-quarter from above and the side (generate first, freeze) |
| `01_front.png` | from the root end (tail) / from the front (crest) |
| `02_back.png` | from the tip end (tail) / from behind (crest) |
| `03_left.png` | the part's left side |
| `04_right.png` | the part's right side |
Generate each part's 00 first and freeze it; then 01 to 04 from it so all five show one part with the same shape.
Near-orthographic camera, even soft neutral studio light, no cast shadows. At most one corrective regeneration per
view.

## Do NOT
Draw any part of the griffin (no body, head, beak, wings, legs); add a stand, wire or base plate; change the colours;
crop the part.

## Records
`generation_runs.json` in references_hd/ (prompt, input paths and sha256, outputs, selected flag, reason) and one
`selected_views_review.png` per part folder.
