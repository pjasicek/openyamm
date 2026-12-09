# Arcane school: art, effects and sounds (2026-12-07)

The art, effects and sounds for the Arcane school designed in
[the spellbook expansion study](../../../devdocs/plans/SPELLBOOK_EXPANSION_STUDY.md) (section 4 for the rules,
section 8 for this production). Review page: the Artifact "Arcane school review", built from `viewer/`.

## Folders

- `masters/`: Codex image generation (brief `CODEX_BRIEF.md`, list `art.json`, references `refs/`, batches
  `scripts/run_batch.sh`). `raw/rejected/` holds two masks with real-world signs (a hexagram, runic letters).
- `mockup/`, `runtime_x2/`, `previews/`: the spellbook page (`scripts/build_page.py`, which reuses the MAW class
  spellbook study's helpers).
- `captures/review/`: in-game captures (`tours/review.yml`, written by `scripts/write_review_tour.py`).
- `viewer/`: the review page (`scripts/build_viewer.py` + `scripts/viewer.template.html`).

## Rebuild

1. `python3 -I scripts/install_fx.py`: effect sprites from the masks, their bindings and provenance, then the effect
   library (every assets_dev file is replaced by rename, since they are hard-linked into review mirrors).
2. `python3 -I scripts/build_page.py`: page, tab and spell pictures, placed from `layout.json`. That file comes from
   `python3 -I scripts/layout_page.py` (even gaps between the pictures and to the page's ink; check
   `previews/layout_check.png`); rerun it only when a master changes, then build the page again.
3. `python3 -I scripts/write_review_tour.py`, then the run in its docstring (game slowed to 0.15; an input tour, since
   screenshot tours hold the world). `scripts/capture_sheet.py` makes contact sheets.
4. `python3 -I scripts/build_viewer.py`, then publish `viewer/` to the Artifact.

Sounds live in `level_generation/sounds/arcane_school_20261207/` (`tools/run_elevenlabs.sh`).
