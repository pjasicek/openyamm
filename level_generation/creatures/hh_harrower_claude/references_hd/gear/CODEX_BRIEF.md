# Codex brief: HD masters for the Harrower's armour, cloth, mantle and add-ons (Hesper hellworld look)

Scope: image generation only. Write ONLY into `level_generation/creatures/hh_harrower_claude/references_hd/gear/`.
Do not edit any other file, do not run builds, do not call Meshy.

These masters drive ONE Meshy RETEXTURE of an existing model whose shapes are final. LEFT: the gear a lean demon
hunter wears, shown without the body in its rest pose (arms out): small plates on the shoulders, forearms, knees and
shins; a skirt of long ragged cloth strips hanging from the belt to the shins; a long narrow mantle down the back to the
floor. RIGHT, stacked in rows: a shoulder cap, a bone head crest, a trophy cord (small skulls, teeth and rings on a
cord), a bigger crest and a bigger trophy rack (the huntmaster's). Each image must show exactly the rendered parts from
the same camera (same outlines, same places), painted in the new material look.

## Inputs (attached, in this order)
1. `guides/00_three_quarter.png` - front three-quarter. SHAPE AUTHORITY.
2. `guides/01_front.png` - front. SHAPE AUTHORITY.
3. `guides/02_back.png` - back. SHAPE AUTHORITY.
4. `guides/03_left.png` - from the left. SHAPE AUTHORITY.
5. `guides/04_right.png` - from the right. SHAPE AUTHORITY.
6. `level_generation/creatures/hh_harrower_claude/review/old_tiers.png` - the old creature wearing this gear (explains
   what each piece is; its colours are the OLD look and are replaced). Do NOT paint the body.
7. `level_generation/projects/hesper_hive/concept/art/raw/s01_creatures.png` - STYLE AUTHORITY.

## Deliverables (transparent background, 1536 x 1536, same camera and framing as inputs 1-5)
`00_three_quarter.png` (input 1, generate FIRST), `01_front.png` (2), `02_back.png` (3), `03_left.png` (4),
`04_right.png` (5). Generate 01-04 with the selected 00 as an additional input so all five are the SAME gear. At most
one corrective regeneration per view. Write `generation_runs.json` and `selected_views_review.png`.

## Prompt content (adapt per view)
GAME ASSET TEXTURE REFERENCE: repaint the EXACT parts shown in the render (same shapes, same places, nothing added or
removed, no body, no person, no weapon) in a new material look. Near-orthographic camera, transparent background, no
floor, no shadow, no text. Even soft neutral studio light. Semi-realistic hand-painted game materials, crisp detail.

Materials:
- Plates (shoulders, forearms, knees, shins, shoulder cap): near-black chitin with a dark purple cast, tessellated in
  small triangles like input 7, edged with a thin rim of weathered bone, a few thin ember-orange seams.
- Cloth skirt strips: deep CARMINE red (red leaning to magenta, not orange) heavy hunter's cloth, frayed torn ends,
  darker in the folds, faint dark stains.
- Mantle down the back: the same carmine cloth with broad vertical bands alternating with black.
- Crests, trophy cords and racks: weathered bone (warm off-white to tan, darker at the base), small skulls and teeth,
  dark leather cord, a few dark iron rings.
Do NOT: change shapes, add parts, paint a body, use blue, cyan, green, gold, white porcelain, make anything glow
except the thin seams.

## Per-image checks
Every part present with the render's outline; plates near-black chitin, cloth carmine, trophies and crests bone;
transparent background; views agree.
