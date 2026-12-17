# Fury and Runes: spellbook page art and tabs (2026-12-11)

The Barbarian's Fury page (Cleave, Second Wind, Frenzy; spell rows 155-157) and the Jarl's Runes page (Thunder Rune,
Thunder Bolt, Thunderclap; 158-160; Thunder Bolt replaced Fire Rune, see below) of the advanced_classes layer, advanced classes phase 6a
([plan](../../../devdocs/plans/ADVANCED_CLASSES_IMPLEMENTATION.md); design in
[CLASSES.md](../../../devdocs/hotn/CLASSES.md), "The Fury page" and "The Runes page"). Phase 3 had installed copies
of Summoning's and Arcane's art (the Runes page showed Summoning's wolves under an "ARCANE" banner); this study paints
both pages and their left-column tabs the way [the Summoning page](../summoning_school_20261211/README.md) and
[the Summoning tab](../spellbook_left_tabs_20261211/README.md) were made. Review page and captures:
[the phase 6a presentation](../advanced_classes_presentation_20261211/README.md).

The pictures are also the abilities' icons: every list that shows a spell's icon (battle orders, the solo bar and its
selector, the buff row, the aura journal) draws the spellbook's lit picture (`GameplayObsidianPainter::spellIcon`),
as Summoning's spells do.

## Look

- **Fury**: blood red, ember orange and hot gold sparks (the rage bar's red). Medallion: a raging northern barbarian
  with a great axe raised and a great sword low. Cleave: a great axe's crescent of ember light through a goblin, a
  ratman and a wolf; Second Wind: a wounded barbarian roaring as red-gold light closes his cuts; Frenzy: a berserker
  charging with a sword and an axe in a ragged flame aura. Tab: two crossed battle-axes, ember edges, blood-red coin.
- **Runes**: teal (Runic Power), blue-white lightning with a teal edge. Medallion: the Jarl in a nose-guard helm and
  fur mantle, a mace in each hand, the raised one crackling. Thunder Rune (Novice): a rune mace striking a goblin,
  lightning jumping to a second; Thunder Bolt (Expert): the Jarl's thrown war hammer tumbling through the air in
  storm lightning into a stunned ogre; Thunderclap (Master): two maces clashed, a cone of teal-white thunder throwing
  two ogres back. Tab: one flanged mace whose flanges glow teal. (Fire Rune, a flanged mace burning with an invented
  rune, was the first Novice picture; its master `masters/ru_01_fire_rune.png` stays as the record.)
- Banners read "FURY" and "RUNES". Three abilities make a racial-page layout (Dark Elf, Vampire, Dragon): large
  pictures, the Novice ability under the medallion, Expert and Master on the right page, so the page reads in
  mastery order.
- No real letters or runes: the briefs forbid Futhark letters and every real alphabet. Codex retried six pictures
  whose glyph read like a letter (records in `raw/runs_*.json`); the Runes tab took three rounds (an X is the Futhark
  Gebo, a spiral read as "G:"; `raw/rejected/`), so its mace carries light, not a glyph.

## Folders

- `CODEX_BRIEF.md` (pages: medallions and vignettes) and `CODEX_BRIEF_TABS.md` (tab emblems), the list `art.json`,
  references `refs/` (the original vignettes and medallions, the Summoning page, the original tabs). Batches
  `scripts/run_batch.sh` through `level_generation/creatures/claude_shared/codex_slot.sh`; every raw generation and
  its record are in `raw/` (at most two per picture; the Runes tab and Thunder Bolt three).
- `masters/`: 768 px vignettes and medallions, 256 px tab discs. `scripts/contact_sheet.py` writes
  `previews/contact_sheet.png`.
- `mockup/`, `runtime_x2/`, `previews/`: the pages and tabs (`scripts/build_page.py`, which reuses the MAW class
  spellbook study's page helpers and the left tab study's `to_left`). The normal (sepia) state keeps only the
  caption's dark green rune green (blue well below green); the Runes page's teal glows are toned like the rest.
- `layout.json`: each picture's centre and size (`scripts/layout_page.py`, Summoning's annealing layout with three
  cells per page; `previews/layout_check_<page>.png`).

## Rebuild

1. `bash scripts/run_batch.sh` (skips existing masters).
2. `python3 -I scripts/build_page.py` (the pages alone while `layout.json` is missing), `python3 -I
   scripts/layout_page.py [page]`, then `build_page.py` again. Runes page order: `ru_03_thunder_rune` (slot 1),
   `ru_04_thunder_bolt` (slot 2), `ru_02_thunderclap` (slot 3).
3. `python3 -I scripts/install_runtime.py [page]` (copies only icons that differ): `sbfu000`, `sbfu01a/b`-`sbfu03a/b`,
   `sbru000`, `sbru01a/b` (Thunder Rune), `sbru02a/b` (Thunder Bolt), `sbru03a/b` (Thunderclap),
   `stfud_l`, `stfuu_l`, `strud_l`, `struu_l` (the 18 placeholders) into `assets_dev/engine/icons_x2` (temp file and
   rename, 0644), and the `SpellbookPageFurySpell*`/`SpellbookPageRunesSpell*` rects in
   `assets_dev/engine/ui/gameplay/spellbook.yml` (offsets from the book's centre, size half the x2 picture). Tab icons
   are PNGs there (no `.oytex` cook), as Summoning's.

## Solo page: Terrify and Whirlwind

In a MAW solo run the Fury page shows **Terrify** (spell 161, Novice) in Cleave's slot and **Whirlwind** (162,
Master) in Frenzy's slot; Second Wind and the page `sbfu000` stay (it bakes only the medallion and its banner, nothing
slot-specific). Design: [plan](../../../devdocs/plans/ADVANCED_CLASSES_IMPLEMENTATION.md), "The Barbarian's solo
page". Terrify: the medallion's barbarian roaring, axe and sword held low, a dark red shockwave ring on the ground, a
goblin, a ratman and a wolf fleeing. Whirlwind: the same barbarian spinning, axe and sword out at waist height,
red and ash-grey trails circling him, two goblins and a ratman struck away.

- Brief `CODEX_BRIEF_SOLO.md` (builds on `CODEX_BRIEF.md`; adds Frenzy, the medallion and Cleave as references), list
  `art_solo.json`; `bash scripts/run_batch.sh solo`. Raw takes and records `raw/fury_terrify_1-2.png`,
  `raw/fury_whirlwind_1-2.png`, `raw/runs_fury_*.json`; masters `masters/fury_terrify.png`,
  `masters/fury_whirlwind.png`. Both first takes were retried for a question-mark-like caption glyph.
- The second takes' captions still read as real marks (Terrify's large glyph like a CJK character, Whirlwind's like
  a question mark, a small glyph like a 2), so one caption-only run (`CODEX_BRIEF_CAPTIONS.md`, `bash
  scripts/run_batch.sh captions`; `raw/fury_captions_1.png`, `masters/fury_caption_1-4.png`) made four captions, and
  `build_solo.py` swaps them in: the old caption's ink erased, caption 4 (Terrify) and caption 3 (Whirlwind) pasted
  without the strokes that still read as a letter, a digit or a chevron (`CAPTIONS` in the script). The result is
  `masters/fury_<name>_captioned.png`.
- Runtime `runtime_x2/sbfu04a/b` (Terrify, 417 x 312 like `sbfu01`) and `sbfu05a/b` (Whirlwind, 384 x 363 like
  `sbfu03`): toned with `build_page.py`'s `sepia_state`, fitted and centred on a canvas of exactly the slot picture's
  size, so they use Cleave's and Frenzy's rects unchanged.
- Preview `previews/fury_solo_page.png` (party page and solo page, normal and lit), full size
  `previews/fury_solo_page_normal.png`, `fury_solo_page_highlighted.png`.

Rebuild: `python3 -I scripts/build_solo.py` (after `build_page.py`). Install (not run yet): `python3 -I
scripts/install_solo.py` copies the four PNGs into `assets_dev/engine/icons_x2` (temp file and rename, 0644) and adds
`SpellbookPageFurySpellTerrify` (Cleave's rect, `sbfu04b`/`sbfu04a`) and `SpellbookPageFurySpellWhirlwind` (Frenzy's
rect, `sbfu05b`/`sbfu05a`) right after `SpellbookPageFurySpellFrenzy` in `spellbook.yml`; `--check` only reports.
Which picture a slot shows is the game's choice.

## Runes page: Thunder Bolt replaces Fire Rune (2026-12-11)

Design: [plan](../../../devdocs/plans/ADVANCED_CLASSES_IMPLEMENTATION.md), "The Jarl's Runes page: Thunder Bolt
replaces Fire Rune". The page now reads Thunder Rune (Novice, under the medallion), Thunder Bolt (Expert, right page
top), Thunderclap (Master, right page bottom); Fire Rune's masters and raw takes stay as the record.

- Brief `CODEX_BRIEF_THUNDER_BOLT.md` (builds on `CODEX_BRIEF.md`; adds the medallion, Thunder Rune and Thunderclap
  as references), list `art_thunder_bolt.json`; `bash scripts/run_batch.sh bolt` (one Codex run). Subject: the Jarl
  has just thrown a plain iron war hammer that tumbles end over end (ghost images along its arc) in storm-blue
  lightning into a hulking ogre, who reels stunned with lightning crackling round his head; heavy and physical, not a
  spell bolt.
- Three takes (`raw/ru_04_thunder_bolt_1-3.png`, record `raw/runs_ru_04_thunder_bolt.json`), the third the user's
  cap for a letter-like caption: take 1's large green glyph had an angular letter-like outline, take 2 (caption-only
  edit) used repeated S/C-like marks; take 3 (caption-only edit) was selected: a green ink-splat glyph with two
  counters and small stroke-and-dot clusters. Seen at 3x: nothing reads as a letter or a digit; two small hook
  marks are the nearest to a "7" or "?", too small to read so on the page.
- Codex's master is kept as `masters/ru_04_thunder_bolt_codex.png`; its background cut had punched a round hole in
  the haze between the Jarl and the ogre (the parchment showed as a pale spot), so `scripts/fill_bolt_holes.py` fills
  haze-rimmed holes (the caption glyph's counters stay open) and writes `masters/ru_04_thunder_bolt.png`.
- Layout: `python3 -I scripts/layout_page.py runes` (Fury's entries in `layout.json` kept as they were);
  `previews/layout_check_runes.png`. Thunder Rune's clearance of -2.5 is a speck of page ink always under it (Fire
  Rune had the same), not an edge overlap.
- Runtime: `sbru01a/b` Thunder Rune (463 x 353), `sbru02a/b` Thunder Bolt (418 x 336), `sbru03a/b` Thunderclap
  (402 x 324); `sbru000` and every Fury file (`sbfu000`-`sbfu05`, tabs) came out byte-identical and were not
  reinstalled. `python3 -I scripts/install_runtime.py runes` installed the six and set the rects
  `SpellbookPageRunesSpellThunderrune` (-163, 45, 231 x 176), `...Thunderbolt` (135, -92, 209 x 168),
  `...Thunderclap` (138, 96, 201 x 162); `SpellbookPageRunesSpellFirerune` is gone.
- Preview `previews/runes_thunder_bolt_page.png` (normal and lit; `scripts/runes_preview.py`), full size
  `previews/runes_page_normal.png`, `runes_page_highlighted.png`. Thunder Bolt's haze is a flatter, lighter grey
  than its neighbours' charcoal; it reads, but a later take could match them closer.

Spend: Codex subscription only, no paid API.
