# Codex brief: Fury and Runes ability pages (spellbook page medallions and ability pictures)

## Scope

- Image generation with your built-in image generation tool, plus Python (PIL) only to crop, resize and check your
  own outputs.
- Write only into `level_generation/ui/fury_runes_pages_20261211/` (`raw/` and `masters/`). Do not change existing
  masters or records. No builds, no code changes, no other files touched.

## What this is

The game's spellbook is an old parchment book. Each school has a page with a round engraved medallion at the top left
(a scene) and hand-drawn pictures ("vignettes") of its spells scattered over the page, each with a small caption of
invented magical runes. Two fighter classes get a page of three abilities each:

- **Fury**, the Barbarian's page: a berserker of the north with a two-handed weapon in each hand, who grows stronger
  the angrier he gets. His **rage** is a red bar. Fury's colours: **blood red, ember orange and hot gold sparks**, a
  ragged flame-like glow of rage; steel, fur, skin and leather stay in muted natural tones.
- **Runes**, the Jarl's page: a northern hammer-lord with a mace in each hand, who smashes monsters back and burns
  runes into his maces. His **Runic Power** is a teal bar. Runes' colours: **teal and pale sea-green light** for the
  runes themselves; the Fire Rune's fire is **orange-red**, the Thunder Rune's lightning **blue-white with a teal
  edge**; iron, fur and mail stay muted.

`art.json` lists the pieces: `kind` (vignette or medallion), `file`, `subject` (what to paint). The prompt names the
list positions to do in this run; do those, one image generation each.

## Forbidden in every picture

**No real-world letters or symbols**: no runic (Futhark/Norse) letters, no real alphabet of any kind (Latin, Greek,
Hebrew, Cyrillic...), no numbers, no pentagram, hexagram or star in a circle, no cross, no swastika or sun-wheel, no
Mjolnir pendant, no valknut, no Celtic or Norse knot symbols, no religious symbols. Every "rune" on a mace or stone is
an **invented abstract glyph**: a few short straight strokes, hooks and dots that resemble no letter. Monsters are
fantasy creatures (goblins, ogres, ratmen, wolves), never people of a real nation.

## Inputs (attached images, in this order)

1. `refs/refs_vignettes.png`: eight original vignettes on parchment, each as a pair: left the **highlighted** state
   (full colour), right the **normal** state (sepia). Style authority for vignettes.
2. `refs/refs_medallions.png`: the twelve original school medallions. Style authority for medallions.
3. `refs/ref_summoning_page.png`: the newest page painted for this book (the Summoning school), highlighted state:
   match its level of colour, detail and size of subject on the page.

## Vignettes

Paint the **highlighted (full colour) state** only; the sepia state is derived later from it.

- Style of reference 1: a detailed hand-drawn and hand-coloured illustration with ink hatching, like a page of an old
  grimoire; one subject, dramatic diagonal composition; around it a soft dark hatched charcoal haze that fades to
  nothing (as behind the hand and the lightning in the reference). Colour is concentrated on the magic (the page's
  colours above); fur, skin, cloth, iron and stone stay in muted natural tones. Not glossy, not 3D-rendered, not
  cartoon.
- Add a **rune caption** beside the subject, as every reference has: one large glyph in dark green ink and two or
  three short rows of small glyphs in dark red-brown ink, all invented abstract shapes resembling the reference
  glyphs. **No real letters, words or numbers.** Place it in the empty corner the composition leaves (side or below).
- **Transparent background** (true alpha); no parchment, no frame, no border. The haze is semi-transparent dark
  hatching, not a filled rectangle.
- About as wide as tall, or wider (reference vignettes are 1.0-1.6 times as wide as tall). These pages hold only
  three pictures each, so they are drawn larger than a school's eleven: keep the subject bold and readable when the
  whole picture is shrunk to 28 px (it is also the ability's icon in small lists).
- Prompt base: "Hand-drawn and hand-coloured grimoire illustration of a warrior's ability for a classic fantasy RPG
  spellbook page, in the exact style of the attached reference vignettes (input 1, left of each pair): ink hatching,
  aged painterly colour, soft dark hatched haze fading out behind the subject, a small caption of invented rune glyphs
  (one large dark green glyph, small dark red-brown glyphs), transparent background, no parchment, no frame, no real
  text, no real runic letters. " + the page's colours + " Subject: " + `subject`.

## Medallion

- Paint only the **round scene inside the medallion**, in the style of reference 2: a sepia monochrome engraving
  (warm browns from cream to near black), detailed, illustrative, like an old book plate. **No ring, no knotwork
  border, no banner, no text**: those are added from the original page.
- The scene fills a circle that touches all four edges of a square canvas; keep the important shapes inside the
  central 80 % of the circle (the rim gets covered, and the banner covers the top 15 %: keep heads and raised weapons
  below it). Outside the circle may be plain cream.
- One figure, large, like the Dark Elf, Vampire and Dragon medallions of reference 2: the figure fills most of the
  disc.
- Prompt base: "A circular sepia engraving for a fantasy spellbook school medallion, in the exact style of the
  attached medallion scenes (input 2): monochrome warm brown ink and wash, fine engraving lines, old book plate look.
  The scene fills a circle touching the square canvas edges. No border ring, no banner, no lettering, no real runic
  letters, no star shapes. Scene: " + `subject`.

## Output

- Save every raw generation as `raw/<file stem>_<n>.png`.
- Masters (PNG):
  - vignette: RGBA, crop to the visible content with about 12 px transparent margin, scale so the longer side is
    768 px: `masters/<file>`.
  - medallion: 768 x 768: `masters/<file>`.
- Records: `raw/runs_<file stem>.json` (a JSON list), one record per generated image: `file` (the raw path),
  `prompt`, `selected`, `reason`.
- Check each result against its kind's rules (one subject, rune caption present on vignettes, no real letters or
  real runic letters, no real-world symbol, transparent background where asked, the reference style, the subject
  readable at 28 px). Retry at most once with one targeted correction if a check fails (at most two generations per
  picture).
- Skip any entry whose master already exists, so a rerun resumes.
