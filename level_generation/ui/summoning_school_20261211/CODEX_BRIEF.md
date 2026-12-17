# Codex brief: Summoning school art (spellbook page medallion and spell pictures)

## Scope

- Image generation with your built-in image generation tool, plus Python (PIL) only to crop, resize and check your
  own outputs.
- Write only into `level_generation/ui/summoning_school_20261211/` (`raw/` and `masters/`). Do not change existing
  masters or records. No builds, no code changes, no other files touched.

## What this is

The game's spellbook is an old parchment book. Each school has a page with a round engraved medallion at the top left
(a scene) and hand-drawn spell pictures ("vignettes") scattered over the page, each with a small caption of invented
magical runes. A new school, **Summoning** (a Summoner calls beasts and fiends to fight beside the party, wards,
heals and strengthens them, trades places with them, and at the end calls a towering champion), gets its page
medallion and its eleven spell pictures. Its tab emblem already exists: a beast's paw inside a summoning circle,
painted amber-gold on an oxblood coin. Summoning's colours are **amber-gold and warm orange light with pale
golden-white highlights**; a fiend's fire is a deeper red-orange. Its shapes are plain summoning circles (concentric
rings with small tick marks and invented glyphs), spirit threads and glowing beasts.

`art.json` lists the pieces: `kind` (vignette or medallion), `file`, `subject` (what to paint). The prompt names the
list positions to do in this run; do those, one image generation each.

## Forbidden in every picture

**No real-world occult or religious symbols and no real letters**: no pentagram, no hexagram, no six- or
five-pointed star in a circle, no inverted cross, no runic (Futhark) letters, no zodiac or planet signs, no Hebrew,
Greek, Latin or any other real alphabet, no numbers. A summoning circle is only plain concentric rings with short tick
marks, dots and small invented curl-and-hook glyphs. (The previous school's run rejected a hexagram and runic letters.)
Fiends are fantasy creatures (horned imps, bat-winged devils), never religious figures.

## Inputs (attached images, in this order)

1. `refs/refs_vignettes.png`: eight original vignettes on parchment, each as a pair: left the **highlighted** state
   (full colour), right the **normal** state (sepia). Style authority for vignettes.
2. `refs/refs_medallions.png`: the twelve original school medallions. Style authority for medallions.
3. `refs/ref_tab_summoning.png`: the Summoning tab emblem (the school's colours and its paw-in-a-circle motif).

## Vignettes

Paint the **highlighted (full colour) state** only; the sepia state is derived later from it.

- Style of reference 1: a detailed hand-drawn and hand-coloured illustration with ink hatching, like a page of an old
  grimoire; one subject, dramatic diagonal composition; around it a soft dark hatched charcoal haze that fades to
  nothing (as behind the hand and the lightning in the reference). Colour is concentrated on the magic (amber-gold,
  warm orange, golden-white; fiend fire red-orange); fur, hands, cloth, stone and metal stay in muted natural tones.
  Not glossy, not 3D-rendered, not cartoon.
- Add a **rune caption** beside the subject, as every reference has: one large glyph in dark green ink and two or
  three short rows of small glyphs in dark red-brown ink, all invented abstract shapes resembling the reference
  glyphs. **No real letters, words or numbers.** Place it in the empty corner the composition leaves (side or below).
- **Transparent background** (true alpha); no parchment, no frame, no border. The haze is semi-transparent dark
  hatching, not a filled rectangle.
- About as wide as tall, or wider (reference vignettes are 1.0-1.6 times as wide as tall).
- Prompt base: "Hand-drawn and hand-coloured grimoire illustration of a spell for a classic fantasy RPG spellbook page,
  in the exact style of the attached reference vignettes (input 1, left of each pair): ink hatching, aged painterly
  colour, soft dark hatched haze fading out behind the subject, a small caption of invented rune glyphs (one large
  dark green glyph, small dark red-brown glyphs), transparent background, no parchment, no frame, no real text, no
  pentagram or star shapes. The magic is amber-gold and warm orange light with golden-white highlights. Subject: " +
  `subject`.

## Medallion

- Paint only the **round scene inside the medallion**, in the style of reference 2: a sepia monochrome engraving
  (warm browns from cream to near black), detailed, illustrative, like an old book plate. **No ring, no knotwork
  border, no banner, no text**: those are added from the original page.
- The scene fills a circle that touches all four edges of a square canvas; keep the important shapes inside the
  central 80 % of the circle (the rim gets covered). Outside the circle may be plain cream.
- Prompt base: "A circular sepia engraving for a fantasy spellbook school medallion, in the exact style of the
  attached medallion scenes (input 2): monochrome warm brown ink and wash, fine engraving lines, old book plate look.
  The scene fills a circle touching the square canvas edges. No border ring, no banner, no lettering, no pentagram or
  star shapes. Scene: " + `subject`.

## Output

- Save every raw generation as `raw/<file stem>_<n>.png`.
- Masters (PNG):
  - vignette: RGBA, crop to the visible content with about 12 px transparent margin, scale so the longer side is
    768 px: `masters/<file>`.
  - medallion: 768 x 768: `masters/<file>`.
- Records: `raw/runs_<file stem>.json` (a JSON list), one record per generated image: `file` (the raw path),
  `prompt`, `selected`, `reason`.
- Check each result against its kind's rules (one subject, rune caption present on vignettes, no real letters, no
  pentagram, hexagram or other real-world symbol, transparent background where asked, the reference style). Retry at
  most once with one targeted correction if a check fails (at most two generations per picture).
- Skip any entry whose master already exists, so a rerun resumes.
