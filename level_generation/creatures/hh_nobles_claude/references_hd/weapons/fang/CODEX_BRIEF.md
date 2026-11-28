# Codex brief: HD masters for the Noble fang, a one-handed curved sabre (Hesper, lane V-C2)

Scope: image generation only. Write ONLY into `level_generation/creatures/hh_nobles_claude/references_hd/weapons/fang/`. Do not edit any other file, do not run builds, do not call
Meshy. Use your built-in image generation tool.

These masters drive a Meshy RETEXTURE of an EXISTING 3D model whose shape is final. Show exactly the model's shape
(inputs 1-5) painted in the new material look.

## Inputs (attached, in this order)
1. `guides/mesh_front.png` (front), 2. `guides/mesh_left.png` (left side), 3. `guides/mesh_back.png` (back),
4. `guides/mesh_right.png` (right side), 5. `guides/mesh_tq.png` (three-quarter): renders of the existing model,
SHAPE AUTHORITY (their colours are the OLD look and are replaced).
6. `level_generation/projects/hesper_hive/concept/art/raw/s01_creatures.png`: STYLE AUTHORITY (Hesper hellworld materials: tessellated chitin, bone, thin glowing seams).

## Deliverables (transparent background, 1024 x 1024, unresized returns)
`00_three_quarter.png` (matches input 5, generate FIRST), then with it as an extra input so the design is identical:
`01_front.png` (input 1), `02_back.png` (input 3), `03_left.png` (input 2), `04_right.png` (input 4). Same framing as
the inputs (the object at the same place and size as in its render). At most one corrective regeneration per view.
Also write `generation_runs.json` (prompt, inputs, output, selected flag).

## Prompt content
TASK CONTEXT - GAME ASSET TEXTURE REFERENCE: repaint the EXACT 3D object in the render (same silhouette, proportions,
parts in the same places) in a new material look. Not a new design. One object, centred as in the render,
transparent background, no floor, no shadow, no hands, no text. Even soft neutral studio light, no coloured light.
Semi-realistic hand-painted game materials with crisp fine detail, in the style of input 6.
Materials: blade of blackened bronze with a bright worn antique-gold edge bevel and engraved filigree, a thin ember-orange glowing line along the cutting edge; guard and pommel in antique gold with weathered bone spikes; grip wrapped in dark oxblood leather.
Do NOT change the shape; do not add parts; no blue or cyan; no chrome; glowing parts only where named.
