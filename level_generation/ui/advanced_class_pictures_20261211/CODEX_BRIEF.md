# Codex brief: the Barbarian, Jarl and Marksman class pictures

## Scope

- Image generation with your built-in image generation tool, plus Python (PIL) only to crop, resize and check your
  own outputs.
- Write only into `level_generation/ui/advanced_class_pictures_20261211/` (`raw/` and `masters/`). Do not change
  existing masters or records. No builds, no code changes, no other files touched.

## What this is

The party creation screen shows a small painted picture for each class (128 x 128 in the game, drawn at about 64, 52
and 38 screen pixels; the smallest use is 20 design units above a party slot). The set is one simple object per class
(the Knight a sword, the Archer a bow, the Paladin a shield, the Thief a dagger) or a head (Dark Elf, Dragon,
Minotaur). Three new classes need theirs:

- **Barbarian**: a northern berserker who fights with a two-handed weapon in each hand and grows stronger with rage
  (his bar is blood red).
- **Jarl**: a northern hammer-lord with a mace in each hand who burns glowing runes into his maces (his bar is teal).
- **Marksman**: the ultimate archer, better with a bow than anyone, useless without one (the Archer's picture is
  already a plain bow: the Marksman's must not look like it).

`art.json` lists the variants: `file`, `subject`. The prompt names the list positions to do in this run; do those,
one image generation each.

## Input (attached image)

1. `refs/refs_class_icons.png`: the existing class pictures, on a grey card only for viewing. **Match this style**:
   realistic painted emblem, lit softly from the top left, rich but not glossy, crisp edges, no outline, no frame, no
   background, no ground shadow. Input images are **style references only**: do not reproduce any existing subject.

## Prompt

- The set's common prompt; use it as the base of every prompt, then the `subject`: "Create a SINGLE simple
  transparent class icon for the Carved Obsidian fantasy RPG UI. Follow the clarity of original Might and Magic
  VI/VII party creation icons: one immediately recognizable emblem, one strong clean silhouette. Smooth hand-painted
  inventory-art shading, lightly worn antique brass, muted silver/ivory, restrained natural colors where appropriate.
  Broad simple shapes and minimal surface detail; clearly readable at 40-50 screen pixels on dark green-black stone.
  Soft even highlights from upper left. Center the COMPLETE emblem within a square canvas, occupying about 78% of its
  longest dimension with empty transparent margin on all sides. TRUE transparent alpha background, including inside
  holes. Absolutely no heraldry, coat of arms, backing plaque, ornamental badge, surrounding medallion, filigree,
  wreath, crown, extra equipment, lettering, labels, border, scene, ground or floor shadow. Only the requested
  object, nothing behind it. No photorealistic microtexture, no cartoon emoji, no pixel art."
- **No text, letters, numbers or real runic (Futhark) letters.** A rune is an invented glyph of two or three short
  strokes.
- Must read at 20 px: few large shapes, strong value contrast, no fine clutter.

## Output

- Ask the image tool for a **transparent background** and keep its alpha.
- Crop to the emblem with about 8 px of transparent margin, pad to a square (centred, transparent), and scale with
  high-quality resampling to 512 x 512: `masters/<file>` (RGBA PNG). Every raw generation as
  `raw/<file stem>_<n>.png`.
- Records: write `raw/runs_<file stem>.json` (a JSON list), one record per generated image: `file` (the raw path,
  `raw/...`), `prompt`, `selected`, `reason`.
- Check each result: the object reads at 20 px (downscale and look), no text, transparent background with clean
  edges, the style of the reference set. Retry at most once with one targeted correction if a check fails (at most
  two generations per variant).
- Skip any variant whose master already exists, so a rerun resumes.
