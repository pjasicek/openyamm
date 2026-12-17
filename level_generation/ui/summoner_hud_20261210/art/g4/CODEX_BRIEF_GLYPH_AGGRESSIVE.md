# Codex brief: the Aggressive stance picture, third round (Summoner HUD study, G4)

## Scope

- Image generation with your built-in image generation tool, plus Python (PIL) only to check your own outputs
  (size, true alpha). No other tools.
- Write only into `level_generation/ui/summoner_hud_20261210/art/g4/raw/glyphs3/`. Do not change any other file.

## Why a third round

The pet compartment's Defend button (19.4 units across: about 44 px at 1080p, 29 px on a 720p 4:3 screen) now toggles
between two stances: Defend (the pets fight what comes near the party) and Aggressive (the pets go out after whatever
is fighting the party). Defend keeps its picture, the kite shield with the ivory cross (attached input 2). Aggressive
needs its own picture: **the same shield, made offensive by a forward claw or blade notch**, so a player sees at once
that it is the Defend button in its other state, and also sees that it is the attacking one. It must still read as
that shield at 24 px, and differ from it at a glance. The Attack order's picture (input 3, three claw gashes) shows the
claw style to borrow.

`glyphs3.json` lists the candidates: `id` and `subject`. The prompt names the list positions to do in this run; do
those, one image generation each.

## Inputs (attached images, in this order)

1. `refs/refs_buttons.png`: the HUD studs and touch plates (top row) and the game's action pictures (bottom row: the
   sword, the spell orb, the hand). Style authority for the pictures.
2. `raw/glyphs2/glyph2_defend_b.png`: the installed Defend picture. Keep its shield's shape, tilt, brass rim, dark face
   and ivory cross, its painting style and material.
3. `raw/glyph_attack.png`: the installed Attack picture (three claw gashes). The claw style to borrow.

## Every picture

- The style of inputs 1-3: painted ivory, aged brass, iron, soft top-left light, a faint drop shadow. Not cartoon, not
  glossy plastic, not photoreal 3D.
- **One bold, simple silhouette** that fills about 80 % of the canvas, centred, and still reads at 24 pixels:
  thick parts, few small details, strong contrast with a dark button behind it (light ivory or bright brass
  dominant). A small ember-red accent is allowed; the picture must not turn dark.
- **True transparent background** (real alpha); no plate, no ring, no circle, no backdrop.
- **No text, letters, numbers or runes.**
- Canvas 1024 × 1024.
- Prompt base: "A game UI command picture in the exact style of the attached action icons (input 1, bottom row) and the
  attached Defend shield picture (input 2): painted ivory, aged brass and iron, soft top-left light, a faint drop
  shadow. One bold simple silhouette readable at 24 pixels, centred, filling about 80 % of the square canvas, true
  transparent background, no plate, no circle, no text. Subject: " + `subject`.

## Output

- Save each generation unresized as `raw/glyphs3/<id>.png` (RGBA). If one comes back with an opaque or checkerboard
  background, regenerate it once asking again for true transparency; keep the other as `raw/glyphs3/<id>_alt.png`.
- Write `raw/glyphs3/runs_<first position>.json`: one entry per generation with `id`, `prompt` (the full prompt),
  `inputs`, `output`, `size`, `has_alpha` (true when the corners are transparent) and `selected`.
- Before you finish: each file exists, is RGBA, its four corners have alpha 0, and it has no text.
