# Codex brief: HD masters for five Kreegan weapon/add-on parts in one sheet (Hesper hellworld look)

Scope: image generation only. Write ONLY into `level_generation/creatures/hh_lancer_claude/references_hd/weapons/`.
Do not edit any other file, do not run builds, do not call Meshy.

These masters drive ONE Meshy RETEXTURE of an existing model made of five separate parts laid out in rows, one above
the other (shapes final). Each image must show exactly the rendered parts from the same camera (same outlines, same
positions in the sheet), painted in the new material look.

The parts, bottom row to top row (as in input 2, the front view):
1. Bottom: the ION LANCE, a long two-handed energy lance: a blade-like split muzzle (left end), a housing with four
   window slots (the slots hold separate glowing coils, paint the frames only), a long haft to the right, a fore-grip.
2. The TWIN LANCE: the same weapon with two stacked barrels.
3. A small square GRAFT plate (an alien machine part fused onto a demon's shoulder).
4. The THUNDER MAUL: a huge rectangular block hammer head (right) on a long banded haft (left).
5. Top: two SMOKE-STACK HORNS (short banded iron chimneys with a flared crown) that sit on a demon's head.

## Inputs (attached, in this order)
1. `guides/00_three_quarter.png` - front three-quarter. SHAPE AUTHORITY.
2. `guides/01_front.png` - front. SHAPE AUTHORITY.
3. `guides/02_back.png` - back. SHAPE AUTHORITY.
4. `guides/03_left.png` - seen from the left end (the parts are end-on). SHAPE AUTHORITY.
5. `guides/04_right.png` - seen from the right end. SHAPE AUTHORITY.
6. `level_generation/projects/hesper_hive/concept/art/raw/s01_creatures.png` - STYLE AUTHORITY.
7. `../plates/00_three_quarter.png` - the Lancer's selected brass armour (the lances must match this brass).

## Deliverables (transparent background, 1536 x 1024 landscape, same camera and framing as inputs 1-5)
`00_three_quarter.png` (input 1, generate FIRST), `01_front.png` (2), `02_back.png` (3), `03_left.png` (4),
`04_right.png` (5). Generate 01-04 with the selected 00 as an additional input so all five are the SAME parts.
At most one corrective regeneration per view. Write `generation_runs.json` and `selected_views_review.png`.

## Prompt content (adapt per view)
GAME ASSET TEXTURE REFERENCE: repaint the EXACT parts shown in the render (same shapes, same layout in rows, nothing
added or removed, no hands, no creature) in a new material look, as a texture reference. Near-orthographic camera,
transparent background, no floor, no shadow, no text. Even soft neutral studio light. Semi-realistic hand-painted game
materials with crisp fine detail.

Materials:
- Both lances: housing and blade-muzzle of DULL DARKENED BRASS like input 7 (warm yellow-brown metal, soot in the
  recesses, worn brighter edges, small triangle engraving, bone rivets); the haft and grips soot-black resin with
  dark leather wraps; the coil window frames dark iron; a few thin ember-orange seams near the muzzle.
- Graft plate: pale grey-white ancient alloy with fine machined panel lines and a small cold-blue inset light (an
  alien Ancient machine part), its rim scorched where it is fused to the demon.
- Thunder maul: the block head BLACKENED FORGE IRON (near-black with a faint purple cast, scorched, riveted face
  frames) with thin MOLTEN-ORANGE glowing seams along the frame lines; the haft black iron banded with dark bronze
  collars.
- Smoke-stack horns: blackened, soot-stained iron chimneys with riveted dark-bronze bands, the flared crown rim
  scorched orange-brown inside.
Do NOT: change shapes, add parts, use cyan/blue except the graft's small light, use green, white porcelain or polished
gold, make whole parts glow.

## Per-image checks
Every part present in its row with the render's outline; lances brass, maul and stacks near-black iron; transparent
background; views agree with each other.
