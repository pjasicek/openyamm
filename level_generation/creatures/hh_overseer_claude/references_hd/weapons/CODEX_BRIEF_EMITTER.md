# Codex brief: texture reference views for a fantasy game prop (hand-held ember emitter)

Scope: image generation only. Write ONLY into `level_generation/creatures/hh_overseer_claude/references_hd/weapons/pulse_pistol/`.
No other files, no builds. The images are TEXTURE references for an existing low-poly fantasy game prop: a demon
overseer's hand-held "ember emitter", an organic alien relic carried in one claw in a fantasy role-playing game. Each
image shows exactly the rendered prop's shape from the same camera (inputs 1-4), repainted in the new material look of
input 5. Not a real-world object; stylised hand-painted fantasy game art.

Inputs: 1 `guides/pulse_pistol_left.png` (side), 2 `guides/pulse_pistol_right.png` (other side),
3 `guides/pulse_pistol_tq.png` (three-quarter), 4 `guides/pulse_pistol_front.png` (end-on), 5
`level_generation/projects/hesper_hive/concept/art/raw/s01_creatures.png` (style and palette authority).

Deliverables (1024 x 1024, transparent background, same camera and silhouette as the matching input):
`01_side.png` (input 1, generate first), `02_side_other.png` (input 2), `03_three_quarter.png` (input 3),
`04_end.png` (input 4); generate 02-04 with 01 as an extra input. One corrective retry per view at most. Append the runs
to `../generation_runs.json` (id, prompt, inputs with sha256, output, selected, reason) and write
`selected_views_review.png` in this folder.

Materials: the housing plates near-black chitin with a dark purple cast, tessellated into small triangles; side plates
and the curved lever of weathered bone (warm off-white to tan); the hand-grip wrapped in dark oxblood leather; the two
glass cells and the round core glowing ember orange with thin ember cracks nearby; the end ring bone. Even neutral
studio light. Do NOT change the shape, add parts, or use gold, brass, blue, cyan or white porcelain.
