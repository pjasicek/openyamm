# Codex brief: Time Stop's great clock sigil

One effect mask for the Arcane spell Time Stop. At the moment time stops, the game flashes this sigil across the whole
screen in violet-white light, slowly turning, then fades it. The game takes the image's brightness as the light's
strength and colours it itself.

## The image

- `sigil_great_clock`: a great arcane clock face seen straight on. From the outside in:
  1. a thin outer circle, with a band of fine evenly spaced minute ticks just inside it (60 ticks, every fifth one
     longer and thicker);
  2. twelve invented rune glyphs at the hour positions, each in a small round cartouche, upright towards the centre
     like the numbers of a clock face;
  3. a band of two thin concentric circles with a ring of small gear teeth between them;
  4. an inner ring of twenty-four slim radiating rays, like an astrolabe's rete;
  5. two clock hands from the centre: a long slender hand pointing straight up and a shorter broad hand pointing to
     the right, both ending in ornate arrow tips; a small ring and dot at the centre.
  It must be perfectly round, centred and rotationally balanced (it turns on screen), with empty black between the
  rings so the world shows through.
- **Pure white lines on a pure black background** (#000000 exactly, no vignette, no paper, no gradient, no glow, no
  colour, no shading). Crisp, clean, evenly thick lines, as if drawn with a technical pen.
- Square canvas, the design centred and filling about 94 % of it.
- Invented rune glyphs only. **No real letters, words, numbers, roman numerals, zodiac signs, astrological or
  religious symbols, no hexagram or pentagram.**
- Prompt base: "White line art on a pure black background, a magic symbol for a game visual effect texture: crisp
  clean white lines of even thickness, no shading, no glow, no colour, no texture, centred, filling the square.
  Invented runes only, no letters or numbers. Design: " + the description above.

## Output

- Save every raw generation as `level_generation/ui/arcane_school_20261207/time_stop_vfx/raw/sigil_great_clock_<n>.png`.
- The master: greyscale (mode L), 1024 x 1024, black background kept, centred on the circle's centre (measure the
  outer circle and re-centre if it is off by more than 4 px), saved as
  `level_generation/ui/arcane_school_20261207/time_stop_vfx/masters/sigil_great_clock.png`.
- Record: `raw/runs_sigil_great_clock.json` (a JSON list), one record per generated image: `file`, `prompt`,
  `selected`, `reason`.
- Check the result (pure black background, white lines only, round and centred, no real letters or numerals, twelve
  glyphs, two hands). Generate up to three images and keep the best; retry at most once more with one targeted
  correction if none passes.
- Skip the work if the master already exists.
