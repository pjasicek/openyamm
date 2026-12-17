# Advanced classes presentation (phase 6a), 2026-12-11

Captures and the review page for phase 6a of the advanced classes
([plan](../../../devdocs/plans/ADVANCED_CLASSES_IMPLEMENTATION.md)): the Fury and Runes spellbook pages, the class
pictures on party creation, and the texts that name the Barbarian's and the Jarl's bar where SP stood. The art itself
is made in two studies:

- [`../fury_runes_pages_20261211/`](../fury_runes_pages_20261211/README.md): both pages, their six ability pictures
  (also the abilities' icons everywhere) and their left tabs.
- [`../advanced_class_pictures_20261211/`](../advanced_class_pictures_20261211/README.md): `barbarian.png`,
  `jarl.png` and `marksman.png` in `engine/hud_x2/menus/classes`.

Effects, glows and sounds are phase 6b and live elsewhere.

## Folders

- `captures/`: native captures, `<W>x<H>_<nn>_<what>.png` at 1920 x 1080 and 1440 x 1080, and
  `<W>x<H>_party_creation_*.png`.
- `viewer/`: the review page (`index.html` with its data inlined, `book/`, `shots/`, `classes/`, `art/`), published
  as a private Artifact: https://claude.ai/artifact/VtwT4fmMycaqRQqfVUMKMC
- `scripts/capture/`: `make_fixture.py` (the party: Bjorn, a Grandmaster Fury Chieftain; Sigrun, a Grandmaster Runes
  Warlord; Hakon, a Novice Barbarian; Ari, a Deadeye; Ilsa, a Sorcerer; posed on `oute3`, saved as
  `build/tmp_fury_runes/fury_runes.oysav`), `make_tours.py` (one menu input tour per window size: both pages, a hover
  and a right-click inspect on each, the Novice page, Battle Orders, Quick Reference, the potions popup),
  `captures.sh` and `capture_menu.sh` (isolated runs through `tools/heavy.sh 6` with the private binary
  `build/game/openyamm_fury_runes`), `tour_probe.yml` and `tour_party_creation_<W>x<H>.yml`
  (`make_creation_tours.py`: New Game, Enroth, the class box, each new class picked in the grid, the Marksman chosen
  into the first slot).
- `scripts/build_viewer.py`, `scripts/viewer.template.html`, `scripts/check_viewer.mjs` (headless Chrome, killed on
  every exit path).

## Rebuild

```
cp build/game/openyamm build/game/openyamm_fury_runes
python3 -I scripts/capture/make_fixture.py
bash scripts/capture/captures.sh fixture
python3 -I scripts/capture/make_tours.py 1920x1080 1440x1080
python3 -I scripts/capture/make_creation_tours.py 1920x1080 1440x1080
bash scripts/capture/captures.sh 1920x1080 1440x1080
bash scripts/capture/capture_menu.sh creation-1920 $PWD/scripts/capture/tour_party_creation_1920x1080.yml 1920x1080
bash scripts/capture/capture_menu.sh creation-1440 $PWD/scripts/capture/tour_party_creation_1440x1080.yml 1440x1080
python3 -I scripts/build_viewer.py
node scripts/check_viewer.mjs file://$PWD/viewer/index.html /tmp/shot.png /tmp/phone.png
```
