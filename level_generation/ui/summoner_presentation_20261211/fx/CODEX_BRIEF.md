# Codex brief: Summoner effect masks

## Scope

- Image generation with your built-in image generation tool, plus Python (PIL) only to crop, resize and check your
  own outputs.
- Write only into `level_generation/ui/summoner_presentation_20261211/fx/` (`raw/` and `masters/`). Do not change
  existing masters or records. No builds, no code changes, no other files touched.

## What this is

These masks become particle and decal textures in the game: the game takes their brightness as opacity and colours
them itself (amber and teal for a beast, red and ember for a fiend). They need no reference image. They are for the
Summoner, a caster who calls beasts (wolves, bears, griffins, earth elementals) and fiends (imps, devils) through a
summoning circle drawn on the ground.

- **Pure white lines on a pure black background** (#000000 exactly, no vignette, no paper, no gradient, no glow, no
  colour, no shading). Crisp, clean, evenly thick lines, as if drawn with a technical pen; small details must survive
  at 256 px.
- Square canvas, the design centred and filling about 92 % of it; perfectly round shapes are round and centred.
- Invented rune glyphs only. **No real letters, words, numbers, roman numerals, zodiac signs or religious or occult
  symbols: no pentagram, no star of any number of points, no hexagram, no inverted cross.**
- Prompt base: "White line art on a pure black background, a magic symbol for a game visual effect texture: crisp
  clean white lines of even thickness, no shading, no glow, no colour, no texture, centred, filling the square.
  Invented runes only, no letters or numbers, no stars or pentagrams. Design: " + the subject.

## The masks

1. `fx_summoning_circle.png`: "a beast-summoning circle seen from directly above: an outer double ring, a band between
   the rings holding a ring of small invented curved glyphs alternating with small paw prints, an inner ring, and
   inside it three large curved claw slashes sweeping around the centre like a pinwheel, with a small plain circle at
   the very centre; open space between the parts".
2. `fx_bond_sigil.png`: "a small round sigil of two interlocking crescent shapes, like a fang and a claw curling into
   each other, inside a thin plain ring, with four short tick marks on the ring".

## Output

- Raw generations: `raw/<file stem>_<n>.png` as generated.
- Masters: greyscale (mode L), 1024 x 1024, black background kept: `masters/<file>`.
- Records: `raw/runs_<file stem>.json` (a JSON list), one record per generated image: `file` (the raw path),
  `prompt`, `selected`, `reason`.
- Check each result against the rules above (pure black background, white lines only, round and centred, no real
  letters, no stars or pentagrams). Retry at most once with one targeted correction if a check fails.
- Skip any mask whose master already exists, so a rerun resumes.
