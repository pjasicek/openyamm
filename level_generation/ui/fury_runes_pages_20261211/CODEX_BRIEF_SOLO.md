# Codex brief: the Fury page's solo abilities (Terrify, Whirlwind)

Follow `CODEX_BRIEF.md` in this folder exactly (scope, forbidden marks, vignette style, caption, transparent
background, output, records, retries), with these differences:

- The list is `art_solo.json`, not `art.json`. Both entries are vignettes of the Fury page (blood red, ember orange,
  hot gold sparks; for Whirlwind also ash grey). Fur, skin, steel and leather stay muted natural tones.
- Extra inputs after the brief's inputs 1-3, in this order:
  4. `masters/fu_03_frenzy.png`: the Fury page's Frenzy vignette, already on the page. Match its drawing, hatching,
     colouring, haze and caption **exactly**, and paint the same barbarian (face, mane, beard, fur, bracers, the axe
     and the sword). The new picture sits on the same page beside it and must look like the same hand drew it.
  5. `masters/med_fury.png`: the page's medallion (sepia engraving): the same barbarian, his figure language.
  6. `masters/fu_01_cleave.png`: the Cleave vignette, whose place Terrify takes: its goblin, ratman and wolf are
     how the page draws monsters.
- Shape: each entry's `aspect` field says the picture's proportions (it replaces a picture of that shape).
- No magic look: these are a warrior's deeds. Terrify is a shout (the only colour is the dark red ground ring and a
  few embers); Whirlwind is a spin (the trails are motion, red and ash grey).
- The caption: as on inputs 4 and 6 (one large dark green glyph, two or three short rows of small dark red-brown
  glyphs), invented strokes, hooks and dots, **no letter of any real alphabet and no Futhark rune** (no F-, X-, Y-,
  arrow- or diamond-like shapes, no question marks). If the glyphs read like letters, retry once with that
  correction.
- Records: `raw/runs_<file stem>.json` as the brief says; raw files `raw/<file stem>_<n>.png`; masters
  `masters/<file>` (RGBA, cropped with about 12 px transparent margin, longer side 768 px).
- At most two generations per picture.
