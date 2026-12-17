# Codex brief: the Summoner class picture

## Scope

- Image generation with your built-in image generation tool, plus Python (PIL) only to crop, resize and check your
  own outputs.
- Write only into `level_generation/ui/summoner_presentation_20261211/class_picture/` (`raw/` and `masters/`). Do not
  change existing masters or records. No builds, no code changes, no other files touched.

## What this is

The party creation screen shows a small painted picture for each class (128 x 128 in the game, drawn at about 52, 64
and 38 screen pixels; the smallest use is 20 design units above a party slot). A new class, the **Summoner**, needs
its picture: a mage who calls beasts and fiends to fight beside the party (its first pets are a grey wolf and a small
red horned imp). Its colours are amber-gold and oxblood red, as its spellbook tab (a paw in a summoning circle,
amber-gold on an oxblood coin).

The picture shows **the summoner with a wolf and an imp at their side**, painted as ONE compact emblem group in the
style of the set: heads and shoulders only, like the dark elf, dragon and bull heads of the set, overlapping into a
single tight silhouette, not a scene.

`art.json` lists the variants: `file`, `subject`. The prompt names the list positions to do in this run; do those,
one image generation each.

## Inputs (attached images, in this order)

1. `refs/refs_class_icons.png`: the 21 existing class pictures, on a grey card only for viewing. **Match this style**:
   realistic painted emblem, lit softly from the top left, rich but not glossy, crisp edges, no outline, no frame, no
   background, no ground shadow.
2. `refs/refs_heads.png`: the three head pictures (dark elf, dragon, bull) larger: the authority for how a head is
   painted in this set (three-quarter or profile, cut off cleanly at the neck, no body below).

## Prompt

- The set's common prompt, adapted for a group; use it as the base of every prompt, then the `subject`:
  "Create a SINGLE simple transparent class icon for the Carved Obsidian fantasy RPG UI. Follow the clarity of
  original Might and Magic VI/VII party creation icons: one immediately recognizable emblem, one strong clean
  silhouette. Smooth hand-painted inventory-art shading, lightly worn antique brass, muted silver/ivory, restrained
  natural colors where appropriate. Broad simple shapes and minimal surface detail; clearly readable at 40-50 screen
  pixels on dark green-black stone. Soft even highlights from upper left. Center the COMPLETE emblem within a square
  canvas, occupying about 78% of its longest dimension with empty transparent margin on all sides. TRUE transparent
  alpha background, including inside holes. Absolutely no heraldry, coat of arms, backing plaque, ornamental badge,
  surrounding medallion, summoning circle, filigree, wreath, crown, extra equipment, lettering, labels, border,
  scene, ground, glow, magic effects or floor shadow. Only the requested figures, nothing behind them. No
  photorealistic microtexture, no cartoon emoji, no pixel art."
- Input images are **style references only**: do not reproduce any existing subject or the sheet.
- The three figures must read at 20 px: few large shapes, strong value contrast between them (dark oxblood hood,
  mid-grey wolf, red imp), no fine clutter, no tiny props. The summoner's face partly shadowed by the hood, human, not
  skeletal, no glowing eyes. The imp is a fantasy creature (small curved horns, pointed ears), never a religious
  figure.
- **No text, letters, numbers, runes or symbols.**

## Output

- Ask the image tool for a **transparent background** and keep its alpha.
- Crop to the emblem with about 8 px of transparent margin, pad to a square (centred, transparent), and scale with
  high-quality resampling to 512 x 512: `masters/<file>` (RGBA PNG). Every raw generation as
  `raw/<file stem>_<n>.png`.
- Records: write `raw/runs_<file stem>.json` (a JSON list), one record per generated image: `file` (the raw path,
  `raw/...`), `prompt`, `selected`, `reason`.
- Check each result: all three figures present and told apart at 20 px (downscale and look), no text, no circle or
  scene, transparent background with clean edges, the style of the reference set. Retry at most once with one
  targeted correction if a check fails (at most two generations per variant).
- Skip any variant whose master already exists, so a rerun resumes.
