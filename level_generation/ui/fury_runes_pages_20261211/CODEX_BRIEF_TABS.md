# Codex brief: the Fury and Runes spellbook tab emblems

## Scope

- Image generation with your built-in image generation tool, plus Python (PIL) only to crop, resize and check your
  own outputs.
- Write only into `level_generation/ui/fury_runes_pages_20261211/` (`raw/` and `masters/`). No builds, no code
  changes, no other files touched. Skip a tab whose two masters already exist.

## What this is

The game's spellbook is an old parchment book. A school is chosen with a small parchment tab on the book's edge that
carries a round emblem: idle, a dark brown line drawing inside a thin circle; selected, the same emblem painted in
colour inside a round coin with a thin dark rim. Two new ability pages need their own emblems (today they borrow the
Summoning paw and the Arcane star):

- **Fury** (the Barbarian's rage): emblem **two great battle-axes crossed in an X**, broad simple blades, short
  hafts. Selected colours: pale steel axe heads with a hot ember-orange glow along their edges, on a **deep blood-red
  coin**, thin dark rim.
- **Runes** (the Jarl's Runic Power): emblem **one heavy flanged mace standing upright**, its round flanged head
  carrying **no glyph at all**: instead the edges of its flanges and a few thin cracks between them glow bright teal,
  as if runic power burned inside the iron, with two or three small teal sparks. Round 1 asked for an X with a dot
  (the Futhark letter Gebo) and round 2 for a curled hook with two dots (it read as "G:"); both were rejected, so the
  head carries light only. Selected colours: dark iron mace, the glowing edges bright **teal**, a faint teal halo round
  the head, on a **deep slate-teal coin**, thin dark rim.

No letters, no real runic (Futhark) letters, no numbers, no star or religious symbols. One bold simple shape that
reads at 34 px: the emblem fills about 65 % of the disc, nothing thin or fussy.

## Input (attached image)

1. `refs/refs_tabs.png`: original school tabs, each as a pair: left the line-drawn idle state, right the painted
   selected state. Style authority.

## One image per tab, two discs

- One image with **two discs side by side** on a transparent background (true alpha), the same emblem in both.
  Left: the idle state, a simple dark brown ink line drawing of the emblem inside a thin circle, transparent inside,
  like the left tabs of the reference. Right: the selected state, the emblem painted in colour inside a round coin
  with a thin dark rim, like the right tabs of the reference.
- Prompt base: "Two round spellbook school tab emblems side by side on a transparent background, in the exact style
  of the attached tabs. Left: a simple dark brown ink line drawing of the emblem inside a thin circle, transparent
  inside. Right: the same emblem painted in rich colour inside a round coin with a thin dark rim. Bold simple emblem
  readable at 34 pixels, no text, no letters. Emblem: " + the tab's emblem and colours above.

## Output

- Save every raw generation as `raw/tab_<fury|runes>_<n>.png`.
- Masters: split at the gap between the two discs, crop each to its disc with 4 px margin, pad to square and scale to
  256 x 256 RGBA: `masters/tab_<fury|runes>_d.png` (left, line drawing) and `masters/tab_<fury|runes>_u.png` (right,
  painted). Outside each disc must be fully transparent.
- Records: `raw/runs_tab_<fury|runes>.json` (a JSON list), one record per generated image: `file`, `prompt`,
  `selected`, `reason`.
- Check: two discs, the same emblem in both, no text or real letters, transparent background (real alpha, not a
  painted checkerboard), the idle disc transparent inside its circle, the style of the reference. Retry at most once
  with one targeted correction if a check fails.
