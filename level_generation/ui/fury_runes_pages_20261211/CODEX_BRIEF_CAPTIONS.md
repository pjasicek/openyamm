# Codex brief: rune captions for the Fury solo vignettes

The Terrify and Whirlwind vignettes (`masters/fury_terrify.png`, `masters/fury_whirlwind.png`) passed except their
captions: Whirlwind's large green mark read as a question mark and one small glyph as the digit 2; Terrify's large
green mark resembled a CJK character. Their captions are replaced by new ones; this run paints only captions.

## Scope

- One image with your built-in image generation tool, plus Python (PIL) only to cut and check your own output.
- Write only into `level_generation/ui/fury_runes_pages_20261211/` (`raw/` and `masters/`). Change nothing else.

## Inputs (attached)

1. `masters/fu_03_frenzy.png`: the Frenzy vignette; its caption (lower right: one large dark green glyph, three short
   rows of small dark red-brown glyphs) is the style: the same brush-ink stroke weight, rounded stroke ends, colours.
2. `refs/refs_vignettes.png`: the original game's captions beside each vignette, for shape character.

## What to paint

One wide image, **transparent background**, holding **four separate captions** in a row with wide empty gaps between
them (so they can be cut apart). Each caption: one large glyph in dark green ink (about 1.6 times as tall as the small
rows together), and to its right three short rows of three or four small glyphs in dark red-brown ink. Flat ink, no
parchment, no haze, no frame, no shading, no shadow.

Every glyph is an **invented abstract mark** built from 2-4 short straight strokes at odd angles, small hooks and
separate dots. Each must look like **no character of any writing system**: no Latin, Greek, Cyrillic, Hebrew, Arabic
or CJK character, no Futhark rune, no digit, no punctuation (no question mark, no exclamation mark, no colon, no
semicolon), no arrow, no star, no cross, no X, no Y, no Z, no S, no 7, no 2, no heart, no religious symbol. Vary the
four large glyphs from each other; they should feel like a forgotten script, not like any real one.

## Output

- `raw/fury_captions_1.png` (the generation as made).
- `masters/fury_caption_1.png` ... `fury_caption_4.png`: each caption cut out with about 8 px transparent margin,
  RGBA, at the generated resolution (not upscaled).
- Record: `raw/runs_fury_captions.json` (a JSON list): `file`, `prompt`, `selected` (true), `reason` (a line on
  each caption: does any glyph resemble a real character, and which).
- One generation only.
