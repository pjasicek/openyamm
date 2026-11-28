# Codex brief: crucible prop for the Crucible Mother (hh_cinderling boss variant)

Scope: image generation only. Write ONLY into `level_generation/creatures/hh_cinderling_claude/references_prop/`.
No other files, no builds, no Meshy.

Inputs (attached, in order):
1. `references_hd/00_three_quarter.png` — the Cinderling (the boss is this imp scaled x3). Material authority:
   purple-black chitin, dark red flesh, bone-coloured horn/claw, ember-orange cracks.
2. `source/concept_lineup.png` — the Hesper Kreegan concept line-up (materials and mood only; ignore the creatures).

The prop: the **crucible** the Crucible Mother carries on her back between her wings. A squat, heavy,
round-bellied smelting crucible about as wide as it is tall (wider at the shoulder than at the base, a thick rolled
lip, a short pouring spout on one side). Body of rough black-grey cast iron / basalt with a slightly vitrified,
heat-scarred surface; thin ember-orange cracks glowing in the walls; two or three bands of purple-black Kreegan
chitin wrap it like ribs/straps, ending in curved bone-coloured hooks at the bottom (where it is fused to the
creature's spine). Its open top is filled to just under the lip with **molten metal**: bright yellow-orange-white
glowing liquid with a darker cooling crust skin broken into plates. Semi-realistic game prop, sharp fine detail.

## Deliverables (1024 x 1024, transparent background, one object, centred, generous margin, no text)
- `00_three_quarter.png` — front three-quarter view from about 35 degrees above, so the molten top is clearly visible
  and the spout is on the right.
- `01_side.png` — pure side view at the crucible's mid height (the molten surface just hidden behind the lip),
  spout on the right.
- `02_top.png` — straight top-down view of the molten surface inside the lip.
All three: the SAME crucible (same proportions, same bands and hooks). Even soft neutral studio light (no dramatic
lighting, no rim light); the molten metal is self-lit but casts no light halo, flames, smoke, sparks or glow outside
the object. No floor, no shadow, no creature, no straps hanging free.

Do NOT: add handles, chains, runes, text, skulls, flames rising from it, smoke; do not make it a cooking pot or a
cauldron on legs; do not crop it.

Checks per image (re-run before selecting, at most one corrective regeneration per view): whole object inside the
frame with margin; transparent background; 1024 x 1024; same object in all three; molten surface visible in 00 and 02.

Records: `generation_runs.json` (id, prompt, inputs with sha256, output path, selected flag, reason) and
`selected_views_review.png` contact sheet.
