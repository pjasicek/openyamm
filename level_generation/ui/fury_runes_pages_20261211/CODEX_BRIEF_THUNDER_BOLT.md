# Codex brief: the Runes page's Thunder Bolt vignette

Thunder Bolt replaces Fire Rune on the Jarl's Runes page: the Jarl hurls a war hammer that spins through the air
wreathed in storm lightning and stuns the monster it hits. The page now reads Thunder Rune (Novice), Thunder Bolt
(Expert), Thunderclap (Master).

Follow `CODEX_BRIEF.md` in this folder exactly (scope, forbidden marks, vignette style, caption, transparent
background, output, records, retries), with these differences:

- The list is `art_thunder_bolt.json`, not `art.json`. Its one entry is a vignette of the Runes page: teal and pale
  sea-green light for the Runes, the lightning **storm-blue and blue-white with a teal edge** (as Thunder Rune's bolt
  and Thunderclap's cracks). Iron, fur, mail, skin and the ogre stay muted natural tones. No fire, no orange glow.
- Extra inputs after the brief's inputs 1-3, in this order:
  4. `masters/med_runes.png`: the page's medallion (sepia engraving): the Jarl, his nose-guard helm, braided beard,
     fur mantle over mail.
  5. `masters/ru_03_thunder_rune.png`: the Thunder Rune vignette, on the same page: its lightning (blue-white core,
     teal edge, sparks), its hatching, haze and caption are the style to match **exactly**.
  6. `masters/ru_02_thunderclap.png`: the Thunderclap vignette, on the same page: the same Jarl seen in colour, and
     how the page draws ogres. The new picture sits between inputs 5 and 6 and must look drawn by the same hand.
- Shape: the entry's `aspect` field gives the proportions.
- Heavy and physical: a thrown hammer, a warrior's deed with lightning on it, **not a spell bolt, not a beam, not a
  glowing projectile**. The hammer is plainly an iron war hammer (squared head, short haft) and readable at 28 px;
  its spin shows as faint ghost images along the arc. The hammer carries no rune or mark at all (plain iron).
- The caption: as on inputs 5 and 6 (one large dark green glyph, two or three short rows of small dark red-brown
  glyphs), invented strokes, hooks and dots, **no letter of any real alphabet, no digit and no Futhark rune** (no F-,
  X-, Y-, Z-, S-, arrow- or diamond-like shapes, no question marks, no 2 or 7, nothing like a CJK or Arabic
  character). Check every glyph, large and small, for a resemblance to a real character; if one reads like a letter,
  a digit or punctuation, retry once with that correction (edit only the caption, keep the painting).
- Records: `raw/runs_ru_04_thunder_bolt.json` as the brief says; raw files `raw/ru_04_thunder_bolt_<n>.png`; master
  `masters/ru_04_thunder_bolt.png` (RGBA, cropped with about 12 px transparent margin, longer side 768 px).
- At most two generations (a third only if the prompt of this run says so, for a caption glyph that still reads as a
  real character).
