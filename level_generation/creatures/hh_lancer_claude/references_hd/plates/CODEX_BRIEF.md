# Codex brief: HD masters for the Kreegan Lancer's armour plates (Hesper hellworld look)

Scope: image generation only. Write ONLY into `level_generation/creatures/hh_lancer_claude/references_hd/plates/`.
Do not edit any other file, do not run builds, do not call Meshy.

These masters drive a Meshy RETEXTURE of an EXISTING 3D armour set whose shape is final: the plates a demon soldier
wears (shown without the body, in the body's rest pose with the arms out). Each image must show exactly the rendered
plates from the same camera (same outline, same pieces in the same places), painted in the new material look.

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

Materials (every plate): heavy war-plate of DULL, DARKENED BRASS: warm yellow-brown metal (not gold, not copper,
not polished), soot and grime in the recesses, worn brighter brass on raised edges, hammered texture, the plate faces
engraved and riveted in a pattern of small triangles like the chitin of input 7; bone-coloured rivets and a few small
bone spikes/studs at the plate rims; a few thin ember-orange glowing seams between plate sections (small, not
everywhere). The single tall spike on top (a head crest horn) is weathered bone. Inside faces of the plates darker
soot-black brass.
Do NOT: change shapes, add or remove plates, paint a body or flesh, use blue, cyan, green, purple paint, white
porcelain or mirror-polished gold, make the plates glow.

## Per-image checks
Matches its render's outline and every plate is present in the same place; brass (yellow-brown) not gold/copper/red;
triangle engraving visible; ember seams few and thin; transparent background; the left/right views agree with
front/back.
