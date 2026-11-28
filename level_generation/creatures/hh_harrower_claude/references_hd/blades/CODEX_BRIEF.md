# Codex brief: HD masters for two warglaives (Hesper hellworld look)

Scope: image generation only. Write ONLY into `level_generation/creatures/hh_harrower_claude/references_hd/blades/`.
Do not edit any other file, do not run builds, do not call Meshy.

These masters drive ONE Meshy RETEXTURE of an existing model of two warglaives laid out in two rows (shapes final): a
warglaive is a twin-bladed crescent weapon held at a centre grip. Bottom row: the hunters' warglaive (a smooth bow
with a ring grip). Top row: the huntmaster's longer warglaive (a stepped, toothed bow). Each image must show exactly
the rendered blades from the same camera (same outlines, same places), painted in the new material look.

## Inputs (attached, in this order)
1. `guides/00_three_quarter.png` - three-quarter. SHAPE AUTHORITY.
2. `guides/01_front.png` - front (the broad flat of both blades). SHAPE AUTHORITY.
3. `guides/02_back.png` - back. SHAPE AUTHORITY.
4. `guides/03_left.png` - end-on from the left. SHAPE AUTHORITY.
5. `guides/04_right.png` - end-on from the right. SHAPE AUTHORITY.
6. `level_generation/projects/hesper_hive/concept/art/raw/s01_creatures.png` - STYLE AUTHORITY.

## Deliverables (transparent background, 1536 x 1024 landscape, same camera and framing as inputs 1-5)
`00_three_quarter.png` (input 1, generate FIRST), `01_front.png` (2), `02_back.png` (3), `03_left.png` (4),
`04_right.png` (5). Generate 01-04 with the selected 00 as an additional input so all five are the SAME blades. At most
one corrective regeneration per view. Write `generation_runs.json` and `selected_views_review.png`.

## Prompt content (adapt per view)
GAME ASSET TEXTURE REFERENCE: repaint the EXACT blades shown in the render (same shapes, nothing added or removed, no
hands) in a new material look. Near-orthographic camera, transparent background, no floor, no shadow, no text. Even
soft neutral studio light. Semi-realistic hand-painted game materials, crisp detail.

Materials: blade bodies of dark blackened bone-steel (near-black with a faint purple cast), honed edges a lighter worn
steel-grey bevel, the spines and teeth weathered bone; the centre grip wrapped in deep carmine leather with dark iron
collars; small triangle-tessellated engraving on the flats; a thin ember-orange line along the inner edge of each
blade (thin, not glowing everywhere). The huntmaster's (top) has bone-ivory inlays along the flats.
Do NOT: change shapes, use blue, cyan, green, gold, white porcelain, make the blades glow.

## Per-image checks
Both blades present with the render's outlines; dark blades with bone teeth and carmine grips; transparent background;
views agree.
