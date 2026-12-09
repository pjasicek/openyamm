# Kore trees (lane P, route T)

Kore's tree decorations (`kore/lanes/P.md`, `P_INVENTORY.md` section 4), made by MM8's tree pipeline
(`level_generation/decorations/mm8_3d/trees_other/`, copied here unchanged except as listed below) plus
`trees_broadleaf`'s `make_willow.py` and `undergate.py`. Bindings: `binding.yml` (merged by Kore's `build.py`).

## Build a species

```sh
python3 scripts/make_silhouettes.py      # silhouettes/<id>.png (the drawn and borrowed envelope cards)
python3 scripts/paint_silhouettes.py gen|cut <id>   # Codex-painted cards (blue screen): blossom, willow
python3 scripts/make_blossom_atlas.py    # shared/blossom_* (the cradle type trees)
python3 scripts/make_orchard_atlas.py    # shared/orchard_* (the blossom tree: five-petal flower clusters)
python3 scripts/make_willow_atlas.py     # shared/willow_* (the willow's clump cards: narrow leaves, final colour)
[P_GATE=1] ./build.sh <id> [--install]   # lane P's gate (p_heavy.sh, 8 GB) for the whole build (1 to 2 minutes)
python3 scripts/install.py <id>          # install a built species without rebuilding (winding check first)
```

`build.sh` runs prepare (envelope) -> the kind's builder (`conifer_build.py`, `sculpt_build.py`, or `build_tree.py`
with `make_willow.py` when the crown has `moss`) -> impostor -> export -> `post_process.py` (validation, card cuts)
-> `review.py`, `lod_check.py`, `undergate.py <id> build`, `stack_sheet.py`. Sheets: `review/<id>/sheet.png`
(compare + LOD consistency) and `review/<id>/under_build.png` (under-crown gate). Copies for the lane:
`output/kore/review/P/tree_<id>_*.png`.

A species file (`species/<id>.json`) gives `kind`, `sprite` (a card in `silhouettes/`), `height_units` (map units;
81.7 a metre), the atlas and its cells, target colours and the kind's settings. Output `work/<id>/kr_tree_<id>.glb`;
installed as `worlds/kore/models/kr_tree_<id>.glb` by `tools/install_model.py --world kore --root output/kore/root`
(`KORE_ROOT=assets_dev` after lane E's mount switch).

## Changes from MM8's pipeline

- `common.py`: Kore species (silhouette card + `height_units`, no MM8 inventory), `kr_tree_<id>.glb`,
  `install_args()` for `--world kore`; `post_process.py --install` and `install.py` check winding first.
- Blender 5.3 fixes: `bake_impostor.py` and `clump_cards.py` link the Vector Transform's `Vector` socket by name
  (its first input is now `LightIndex`: the impostor normal maps came out flat and the far level 35 % dark);
  `build_tree.py` loads the Sapling Tree Gen extension from `~/.config/blender/5.2/extensions` for its own process
  when the running Blender has none.
- `render_review.py` has `trees_broadleaf`'s under-crown views (`upward`, `low34`) for `undergate.py`.
- `build_tree.py`: the willow's strand keep fractions come from the species (`crown.moss.keep`).
- `make_willow.py` reads `shared/leaves.json`; its strand leaves come from `source/LeafSet018` (ambientCG, CC0).
- `make_shell_atlas.py` keeps twigs out of the blossom atlases' shells as for the leaf atlas.
- Opt-in species options (absent = the other species bit-identical): `sculpt_build.py` `leaves.pad_sets` (each pad
  one set of cells: pink or white pads), `sculpt.bark_lod` (bark sides and ring spacing per level), `bark.moss`
  (olive moss on up-facing bark and the foot); `build_tree.py` `crown.moss.drape` (strands from anywhere on each
  clump's outer side, tangential, hanging to the envelope's lower outline in layered lengths; `moss.grow` widens
  them per level) and `moss.tinted` (strands take the leaf tint as the cards).
- `make_willow.py` normalises the strands to the species atlas's mean (unchanged for `leaves`).
- `build.sh` passes `--python-exit-code 1` to Blender, so a failed script stops the build (it used to go on with a
  stale blend).
- COLOR_0 is exported as normalised 16-bit: a leaf tint above 1 is clamped, so a species' colour belongs in its
  atlas (the orchard and willow atlases carry their final colour; their target_srgb equals the atlas mean).

## Species (2026-12-05)

| Id | Kind | Height | Envelope | LOD triangles | State |
| --- | --- | ---: | --- | --- | --- |
| `cypress` | conifer, needle atlas | 1,152 | drawn (`make_silhouettes.py`) | 2,972 / 1,298 / 499 / 4 | installed |
| `broadleaf` | sculpt (MM8 tree17's limbs and pads, spread x 0.8) | 900 | stand-in: tree17's sprite squeezed to 0.8 | 2,955 / 1,291 / 496 / 4 | installed |
| `blossom` | sculpt traced from its card, orchard atlas, 70 % pink pads | 698 | Codex card | 2,973 / 1,295 / 496 / 4 | installed |
| `willow` | clump, willow atlas, 800 draped strands | 946 | Codex card | 2,963 / 1,264 / 484 / 4 | installed |
| `poplar` | conifer, leaf atlas, autumn gold | 1,100 | drawn | 2,984 / 1,298 / 499 / 4 | first sheet |
| `sapling` | sculpt (the blossom's), cards 0.45 | 233 | the blossom's | 2,917 / 1,295 / 496 / 4 | installed (`kr_tree_sapling`) |
| `cradle_grown`, `cradle_type_grown` | sculpt (the broadleaf's limbs, trunk x1.3, twisted); the type tree on the blossom atlas's white cells, pale | 560 | the broadleaf's | 2,820 / 1,288 / 495 / 4 | composed onto the Cradle's bed (`props/kr_kit_claude/cradle/compose.py`), never bound alone |
| `cradle_young`, `cradle_type_young` | sculpt, a slender forked young tree | 330 | the broadleaf's | 1,936 / 985 / 415 / 4 | the same |
| `cradle_sapling` | sculpt, a stem and four tufts | 130 | the broadleaf's | 727 / 287 / 165 / 4 | the same (its under-crown check does not apply) |

The broadleaf's stand-in envelope is to be replaced by a Codex-painted card (`paint_silhouettes.py`), and the
blossom's orchard atlas (procedural, the pipeline's own) by lane T's blossom atlas when it lands.
