# Codex brief: HD masters for the five Kreegan court weapons in one sheet (Hesper hellworld look, lane V-C2b)

Scope: image generation only. Write ONLY into `level_generation/creatures/hh_nobles_claude/references_hd/weapons/combined/`.
Do not edit any other file, do not run builds, do not call Meshy.

These masters drive ONE Meshy RETEXTURE of an existing model made of five separate weapons laid out in rows, one above
the other (shapes final). Each image must show exactly the rendered weapons from the same camera (same outlines, same
positions in the sheet), painted in the new material look.

The weapons, bottom row to top row (as in input 2, the front view):
1. Bottom: the NOBLE FANG, a one-handed curved sabre with a wrapped grip: blade of blackened bronze with a bright worn antique-gold edge bevel and engraved filigree, a thin ember-orange glowing line along the cutting edge; guard and pommel in antique gold with weathered bone spikes; grip wrapped in dark oxblood leather.
2. The NOBLE SIDEARM, a short ornate energy emitter (small, hand-held, holstered): body of near-black chitin plates with a purple cast and antique-gold trims, a weathered bone grip, a small ember-orange glowing emitter crystal at the muzzle and a few thin ember seams.
3. LADY SSEKH'S FANG, a long curved fang-shaped blade: blade of polished pale bone with a rose-carmine stain toward the root and a thin violet glowing line along the inner edge; guard of near-black chitin with rose-gold trims; grip wrapped in deep rose-carmine cloth.
4. LORD MRAAL'S PHASE CLEAVER, a huge two-handed crescent cleaver head (left) on a long haft (right): blade of obsidian iron (black-grey forged metal with a faint dark purple sheen, hammered texture, brighter worn grey edge bevel), deep violet glowing cracks across the blade, bone spikes on the back of the blade; long haft of black iron with bone bands.
5. Top: LORD XITH'S STORM RIFLE, a long two-handed energy rifle: gunmetal-black metal body and barrel with fine engraving, white-gold coil rings around the barrel, white-gold glowing capacitor slots and muzzle, weathered bone stock plates.

## Inputs (attached, in this order)
1. `guides/00_three_quarter.png` - front three-quarter. SHAPE AUTHORITY.
2. `guides/01_front.png` - front. SHAPE AUTHORITY.
3. `guides/02_back.png` - back. SHAPE AUTHORITY.
4. `guides/03_left.png` - seen from the left end (the weapons are end-on). SHAPE AUTHORITY.
5. `guides/04_right.png` - seen from the right end. SHAPE AUTHORITY.
6. `level_generation/projects/hesper_hive/concept/art/raw/s01_creatures.png` - STYLE AUTHORITY (hellworld Kreegan
   materials: near-black purple chitin, bone, thin ember seams).

## Deliverables (transparent background, 1024 x 1024, same camera and framing as inputs 1-5)
`00_three_quarter.png` (input 1, generate FIRST), `01_front.png` (2), `02_back.png` (3), `03_left.png` (4),
`04_right.png` (5). Generate 01-04 with the selected 00 as an additional input so all five are the SAME weapons.
At most one corrective regeneration per view. Write `generation_runs.json` and `selected_views_review.png`.

## Prompt content (adapt per view)
GAME ASSET TEXTURE REFERENCE: repaint the EXACT weapons shown in the render (same shapes, same layout in rows,
nothing added or removed, no hands, no creature) in the new material look, as a texture reference. Near-orthographic
camera, transparent background, no floor, no shadow, no text. Even soft neutral studio light. Semi-realistic
hand-painted game materials with crisp fine detail (engraving, worn edges, wrapped grips).
Do NOT: change shapes, add parts, use green or cyan, make whole weapons glow (only the thin lines and small crystals
named above glow).

## Per-image checks
Every weapon present in its row with the render's outline; materials as listed; transparent background; views agree.
