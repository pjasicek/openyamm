# Summoning school: spellbook page art (2026-12-11)

The Summoner's spellbook page (school id Summoning, spells 144-154, the Summoner layer in
`assets_dev/engine/layers/summoner/`; design in [CLASSES.md](../../../devdocs/hotn/CLASSES.md), "The Summoner").
Summoner phase 1 had installed copies of Arcane's page as stand-ins (`sbsm*` = `sbar*`); this study paints the page
for real, the same way [the Arcane page](../arcane_school_20261207/README.md) was made. Review page: the Artifact
"Summoning page review", built from `viewer/`.

The tab is not made here: the Summoning tab (a paw in a summoning circle, amber-gold on oxblood) comes from
[the left tab column study](../spellbook_left_tabs_20261211/README.md) and stays as it is. The medallion's subject
matches it: a summoner at a summoning circle, a wolf beast and a horned fiend stepping out of it, a paw print on the
stone; "SUMMONING" is written on the banner as Arcane's page writes "ARCANE".

## Folders

- `masters/`: Codex image generation (brief `CODEX_BRIEF.md`, list `art.json`, references `refs/`, batches
  `scripts/run_batch.sh` through `level_generation/creatures/claude_shared/codex_slot.sh`). Every raw generation and
  its record are in `raw/` (at most two per picture).
- `mockup/`, `runtime_x2/`, `previews/`: the page (`scripts/build_page.py`, which reuses the MAW class spellbook
  study's helpers as Arcane's did). One difference: the normal state keeps every caption's large green rune green,
  as the original pages do (the MAW helper's narrow green test left half of them green and half toned brown here).
  `scripts/contact_sheet.py` writes `previews/contact_sheet.png` of the masters.
- Review page: https://claude.ai/artifact/CHcEz2Mbpxzsf9cG4hGP8G (slug 5b6624c7-bab3-4520-8ec9-4c0ef27967b5).
- `captures/`: native captures at 1920x1080 and 1440x1080 (`scripts/capture/`).
- `viewer/`: the review page (`scripts/build_viewer.py` + `scripts/viewer.template.html`, checked with
  `scripts/check_viewer.mjs` in headless Chrome).

## Rebuild

1. `bash scripts/run_batch.sh` (skips existing masters).
2. `python3 -I scripts/build_page.py` (the page alone while `layout.json` is missing), `python3 -I
   scripts/layout_page.py` (even gaps between the pictures and to the page's ink; check `previews/layout_check.png`),
   then `build_page.py` again.
3. `python3 -I scripts/install_runtime.py`: `runtime_x2/sbsm*.png` into `assets_dev/engine/icons_x2` (temp file and
   rename, 0644) and the `SpellbookPageSummoningSpell*` rects in `assets_dev/engine/ui/gameplay/spellbook.yml`
   (offsets from the book's centre, size half the x2 picture). Arcane's art went only to `assets_dev`, so this does too.
4. Captures: `python3 -I scripts/capture/make_fixture.py`, run the fixture headless with the private binary copy
   `build/game/openyamm_summoning_page` (it saves `build/tmp_summoning_page/summoning_page.oysav`: Vela, a
   Grandmaster Summoner, and Nim, a Novice), `python3 -I scripts/capture/make_tours.py 1920x1080 1440x1080`, then
   `bash scripts/capture/captures.sh 1920x1080 1440x1080`.
5. `python3 -I scripts/build_viewer.py`, `node scripts/check_viewer.mjs <file url of viewer/index.html> <png>`, then
   publish `viewer/` to the Artifact.
