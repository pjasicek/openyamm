# Codex brief: the pet compartment built into the party basebar (Summoner HUD study, proposal G4)

## Scope

- Image generation with your built-in image generation tool, plus Python (PIL) only to check your own outputs
  (size, true alpha). No other tools.
- Write only into `level_generation/ui/summoner_hud_20261210/art/g4/raw/`. Do not change any other file: no builds,
  no code, no records outside `raw/`.

## What this is

OpenYAMM's party HUD is the "Obsidian" basebar: a frame of dark green-black marbled stone with thin aged-brass rails
and carved brass corners, the party's oval portraits inside, and a carved brass end ornament at each end holding a
round socket (a scroll on the left, a potion on the right). When the party has a Summoner's pets, the bar grows a
carved compartment at its right end, inside the frame's full height: a divider pillar, a recessed panel, and on it a
round brass "pet compass" with five buttons (Attack in the centre; Defend, Stay, Follow and Recall round it). The
buttons are a brass rim plus a painted illustration. You paint the pieces; they are assembled in a mockup page.

`art.json` lists the pieces: `id`, `canvas` (the size to generate) and `subject`. The prompt names the list positions
to do in this run; do those, one image generation each.

## Inputs (attached images, in this order)

1. `refs/refs_frame.png`: the basebar as the game draws it (top), its right end enlarged (the compartment goes between
   the last portrait and the right border), the socket end ornament and two round sockets, and the frame's eight
   pieces (corners, edges). Style authority for the panel, the pillar, the medallion and the plate.
2. `refs/refs_buttons.png`: top row, the HUD stud (normal, lit) and the touch button plates (normal, active, pressed)
   and a medallion rim; bottom row, the game's action illustrations (sword, spell orb, pause, talk, hand, quick cast).
   Style authority for the rims and the command illustrations.

## Common to every piece

- The exact material language of the inputs: dark green-black marbled stone, aged brass with soft highlights and dark
  recesses, painterly but crisp, lit softly from the top left. Not cartoon, not glossy plastic, not photoreal 3D.
- **True transparent background** (real alpha); no checkerboard pattern, no backdrop colour, no floor, no cast shadow
  outside the object beyond a faint soft drop shadow.
- **No text, letters, numbers, runes or symbols anywhere**, except what the subject names.
- Front view, flat-on, symmetric where the subject is symmetric; one object, centred.

## Frame pieces (positions 1-4: panel, pillar, medallion, plate)

- Prompt base: "A game UI frame piece in the exact style of the attached Obsidian HUD frame (input 1): dark green-black
  marbled stone, thin aged-brass rails, carved brass details, soft top-left light, painterly but crisp. Flat front
  view, centred, true transparent background, no text. Piece: " + `subject`.

## Button rims (position 5)

- Prompt base: "Three round game UI button rims in the exact style of the attached HUD studs and button plates
  (input 2, top row): aged brass, soft highlights, true transparent background, no text. " + `subject`.

## Command illustrations (positions 6-10)

- In the style of input 2's bottom row (the sword, the spell orb, the hand): one clear subject, ivory, brass, steel and
  leather with soft shading and a faint drop shadow, bold silhouette that reads at 40 pixels. No plate, no ring, no
  circle behind it (the rim is added separately), no text, no arrows.
- The subject fills about 80 % of the canvas, centred.
- Prompt base: "A game UI command illustration in the exact style of the attached action icons (input 2, bottom row):
  painted ivory, brass and leather, soft shading, bold simple silhouette readable at 40 pixels, centred, true
  transparent background, no plate, no circle, no text. Subject: " + `subject`.

## Output

- Save each generation unresized as `raw/<id>.png` (RGBA). If an image comes back with an opaque or checkerboard
  background, regenerate it once asking again for true transparency; keep the better one as `raw/<id>.png` and the
  other as `raw/<id>_alt.png`. At most one corrective regeneration per piece.
- Write `raw/runs_<first position>.json`: one entry per generation with `id`, `prompt` (the full prompt you used),
  `inputs` (the attached file names), `output`, `size`, `has_alpha` (true when the corners are transparent) and
  `selected`.
- Checks before you finish: each file exists, is RGBA, its four corners are transparent (alpha 0), and nothing in it
  is text.
