# Codex brief: the pet order pictures, second round (Summoner HUD study, G4)

## Scope

- Image generation with your built-in image generation tool, plus Python (PIL) only to check your own outputs
  (size, true alpha). No other tools.
- Write only into `level_generation/ui/summoner_hud_20261210/art/g4/raw/glyphs2/`. Do not change any other file.

## Why a second round

The party basebar's pet compartment has five round buttons: Attack (29 units across), Defend, Stay, Follow and Recall
(19.4 units; about 44 px at 1080p and 29 px on a 720p 4:3 screen). The first pictures (attached input 3, a sheet of
the five) were three paw prints and a horn: at that size Defend, Stay and Follow read as the same paw. Attack (the
claws) stays. You paint new Defend, Stay, Follow and Recall pictures whose **outlines** differ at a glance, even as
small dark-on-light silhouettes. Two candidates per order; the best is picked at the real size afterwards.

`glyphs2.json` lists them: `id` and `subject`. The prompt names the list positions to do in this run; do those, one
image generation each.

## Inputs (attached images, in this order)

1. `refs/refs_frame.png`: the Obsidian basebar and its pieces (dark green-black stone, aged brass).
2. `refs/refs_buttons.png`: the HUD studs and touch plates (top row) and the game's action pictures (bottom row: the
   sword, the spell orb, the hand). Style authority for the pictures.
3. `refs/refs_glyphs_round1.png`: the first round's five pictures (claws, buckler with paw, paw on a ring, paw on a
   leash, horn). Keep their painting style and material; change the subjects as listed.

## Every picture

- The style of input 2's bottom row and input 3: painted ivory, aged brass, iron, leather, soft top-left light, a faint
  drop shadow. Not cartoon, not glossy plastic, not photoreal 3D.
- **One bold, simple silhouette** that fills about 80 % of the canvas, centred, and still reads at 24 pixels:
  thick parts, few small details, strong contrast with a dark button behind it (light ivory or bright brass
  dominant).
- **True transparent background** (real alpha); no plate, no ring, no circle, no backdrop, no floor beyond what the
  subject names.
- **No text, letters, numbers or runes.**
- Canvas 1024 × 1024.
- Prompt base: "A game UI command picture in the exact style of the attached action icons (input 2, bottom row) and
  the attached first-round pet order pictures (input 3): painted ivory, aged brass and iron, soft top-left light, a
  faint drop shadow. One bold simple silhouette readable at 24 pixels, centred, filling about 80 % of the square
  canvas, true transparent background, no plate, no circle, no text. Subject: " + `subject`.

## Output

- Save each generation unresized as `raw/glyphs2/<id>.png` (RGBA). If one comes back with an opaque or checkerboard
  background, regenerate it once asking again for true transparency; keep the other as `raw/glyphs2/<id>_alt.png`.
- Write `raw/glyphs2/runs_<first position>.json`: one entry per generation with `id`, `prompt` (the full prompt),
  `inputs`, `output`, `size`, `has_alpha` (true when the corners are transparent) and `selected`.
- Before you finish: each file exists, is RGBA, its four corners have alpha 0, and it has no text.
