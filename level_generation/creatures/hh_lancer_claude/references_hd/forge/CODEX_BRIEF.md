# Codex brief: HD masters for the Forgemaster's hull-plate apron (Hesper hellworld look)

Scope: image generation only. Write ONLY into `level_generation/creatures/hh_lancer_claude/references_hd/forge/`.
Do not edit any other file, do not run builds, do not call Meshy.

These masters drive a Meshy RETEXTURE of an EXISTING 3D armour set whose shape is final: the heavy armour a demon
forge-lord wears (shown without the body, in the body's rest pose with the arms out): square hull plates from chest to
knees front and back, three overlapping shoulder lames per side, forearm and shin guards, a head crest spike. Each
image must show exactly the rendered plates from the same camera (same outline, same pieces in the same places),
painted in the new material look.

## Inputs (attached, in this order)
1. `guides_only/00_three_quarter.png` - the plates alone, front three-quarter. SHAPE AUTHORITY.
2. `guides_only/01_front.png` - front. SHAPE AUTHORITY.
3. `guides_only/02_back.png` - back. SHAPE AUTHORITY.
4. `guides_only/03_left.png` - the wearer's LEFT side (the wearer faces image-left). SHAPE AUTHORITY.
5. `guides_only/04_right.png` - the wearer's RIGHT side (faces image-right). SHAPE AUTHORITY.
6. `guides/00_three_quarter.png` - the same plates on the dark body, only to explain what each plate covers. Do NOT
   paint the body.
7. `level_generation/projects/hesper_hive/concept/art/raw/s01_creatures.png` - STYLE AUTHORITY (hand-painted
   hellish Kreegan materials, triangle-tessellated plates, thin ember-orange glowing seams, weathered bone).
8. `level_generation/projects/hesper_hive/concept/map2/art/d08_b_anvil_hall.webp` - the Forgemaster's hall (mood
   only: a forge of black iron, molten orange light).

## Deliverables (transparent background, 1024 x 1536 portrait, same camera and framing as inputs 1-5)
`00_three_quarter.png` (input 1, generate FIRST), `01_front.png` (2), `02_back.png` (3), `03_left.png` (4),
`04_right.png` (5). Generate 01-04 with the selected 00 as an additional input so all five are the SAME armour.
At most one corrective regeneration per view. Write `generation_runs.json` (id, prompt, inputs with sha256, output,
selected, reason) and `selected_views_review.png` (contact sheet of the five).

## Prompt content (adapt per view)
GAME ASSET TEXTURE REFERENCE: repaint the EXACT armour plates shown in the render (same pieces, same silhouette, same
placement, nothing added, no body, no person, no weapon) in a new material look, as a texture reference. Near-
orthographic camera, transparent background, no floor, no shadow, no text. Even soft neutral studio light that shows
form (no coloured or dramatic light). Semi-realistic hand-painted game materials with crisp fine detail.

Materials: the plates are BLACKENED FORGE IRON salvaged from a starship hull: near-black iron with a faint dark
purple cast, scorched and soot-stained, heavy rivet rows along the edges, hammer and weld marks, panel lines that
divide each square plate into a few large triangles; the plate edges and the shoulder-lame rims a slightly lighter
worn iron; thin MOLTEN-ORANGE glowing seams along some panel lines and between plates (a few, bright and thin, like
cooling metal cracks); narrow dark-bronze bands and buckles where plates hinge; the head crest spike weathered bone.
Do NOT: change shapes, add or remove plates, paint a body or flesh, use blue, cyan, green, white or polished gold,
make whole plates glow.

## Per-image checks
Matches its render's outline and every plate is present in the same place; near-black iron (not grey steel, not
brown); molten-orange seams few and thin; transparent background; the left/right views agree with front/back.
