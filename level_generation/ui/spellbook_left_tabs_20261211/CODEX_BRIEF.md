# Codex brief: the Summoning school's spellbook tab emblem

## Scope

- Image generation with your built-in image generation tool, plus Python (PIL) only to crop, resize and check your
  own outputs.
- Write only into `level_generation/ui/spellbook_left_tabs_20261211/` (`raw/` and `masters/`). No builds, no code
  changes, no other files touched.

## What this is

The game's spellbook is an old parchment book. A school is chosen with a small parchment tab on the book's edge that
carries a round emblem: idle, a dark brown line drawing inside a thin circle; selected, the same emblem painted in
colour inside a round coin with a thin dark rim. The new **Summoning** school (a Summoner calls beasts and fiends to
fight beside the party) needs its own emblem; today it borrows the Arcane star.

## Input (attached image)

1. `refs/refs_tabs.png`: original school tabs, each as a pair: left the line-drawn idle state, right the painted
   selected state. Style authority.

## The emblem

- Subject: **a beast's paw print (four toe pads above one large heel pad) standing inside a summoning circle**: a thin
  inner ring just inside the tab's own circle, with six to eight short evenly spaced tick marks or small invented rune
  notches on it. No pentagram, no star, no letters, no numbers, no religious symbols.
- One bold simple shape that reads at 40 px: the paw is large (about 60 % of the disc's width), the ring and ticks
  are thin and secondary.
- Selected state colours: the paw and the circle in glowing amber-gold with a faint warm orange glow, on a deep
  oxblood-red coin, thin dark rim.

## One image, two discs

- One image with **two discs side by side** on a transparent background (true alpha), the same emblem in both.
  Left: the idle state, a simple dark brown ink line drawing of the emblem inside a thin circle, transparent inside,
  like the left tabs of the reference. Right: the selected state, the emblem painted in colour inside a round coin
  with a thin dark rim, like the right tabs of the reference.
- Prompt base: "Two round spellbook school tab emblems side by side on a transparent background, in the exact style
  of the attached tabs. Left: a simple dark brown ink line drawing of the emblem inside a thin circle, transparent
  inside. Right: the same emblem painted in rich colour inside a round coin with a thin dark rim. Bold simple emblem
  readable at 40 pixels, no text. Emblem: a large beast's paw print (four toe pads and a heel pad) inside a thin
  summoning circle ring with eight short tick marks. Colours of the painted coin: glowing amber-gold paw and ring
  with a faint warm orange glow on a deep oxblood-red coin."

## Output

- Save every raw generation as `raw/tab_summoning_<n>.png`.
- Masters: split at the gap between the two discs, crop each to its disc with 4 px margin, pad to square and scale to
  256 x 256 RGBA: `masters/tab_summoning_d.png` (left, line drawing) and `masters/tab_summoning_u.png` (right,
  painted). Outside each disc must be fully transparent.
- Records: `raw/runs_tab_summoning.json` (a JSON list), one record per generated image: `file`, `prompt`,
  `selected`, `reason`.
- Check: two discs, the same paw in both, no text, transparent background (real alpha, not a painted checkerboard),
  the idle disc transparent inside its circle, the style of the reference. Retry at most once with one targeted
  correction if a check fails.
