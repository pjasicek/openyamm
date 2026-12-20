# Paperdoll fitting bench

The static site at <https://oyeditor.jasicek.net/paperdoll/>: the equipment fitting bench (drop armour, helm, belt,
boots or cloak art on every body and get its `complex_item_pictures.txt` row), the downloadable modder pack
`openyamm_paperdolls.zip`, and the PC portrait and paperdoll tabs of [`tools/pc_art`](../pc_art/README.md). Everything
runs in the browser; nothing is uploaded.

This folder holds sources only. The art (`layers/`, the ZIP, `pc/`) is generated from `assets_dev`, so it follows the
tables and icons and never goes into git.

## Build, serve, test

From the repository root, with Pillow, NumPy, SciPy and PyYAML; the PC tabs also need the `assets_source` submodule
(for the selection diamond), the browser check Playwright and installed Google Chrome:

```sh
python3 -B tools/paperdoll_bench/build_site.py --out output/paperdoll_bench/site    # base, layers, ZIP, PC tabs
uv run --with playwright python tools/pc_art/test_site.py output/paperdoll_bench/site --captures output/paperdoll_bench/shots
python3 -m http.server 8899 --bind 127.0.0.1 --directory output/paperdoll_bench/site
# open http://127.0.0.1:8899/ (#portraits, #paperdolls)
```

`--out` defaults to `output/paperdoll_bench/site` and must lie outside this folder. `--no-pc-tabs` writes the base
alone (about 25 s, 46 MB); the PC tabs add `pc/` (about 135 MB, mostly `pc/gear/`). Open the page through a server,
not as a file: browsers block the bench's pixel checks on `file://` pages.

## Deploy (maintainers)

```sh
tools/paperdoll_bench/deploy.sh [site folder] [ssh destination, default: server]
```

It uploads a full build (with the PC tabs) to `/var/www/oyeditor/paperdoll` on the release server
([server notes](../../packaging/server/README.md)), so the hosted copy always equals a repository build: page files
last, stale files deleted at the end, unchanged files skipped by checksum.

## Files

| File | What it is |
|---|---|
| `index.html`, `bench.js`, `bench.css` | The bench page, hand-made. `pc_art/build.py` inserts the PC tabs into the built copy of `index.html`. |
| `guide/index.html` | The pack's guide page (`paperdolls/index.html` in the ZIP), hand-made except four kinds of token filled by the build: `@BENCH_DATA@` (its bench data), `@PORTRAITS_0@` to `@PORTRAITS_4@` and `@PORTRAITS_TOTAL@` (portraits per doll type, from `character_data.txt`). |
| `guide/README.txt` | The pack's README. |
| `build_site.py` | Writes `bench_data.js`, `layers/` and `openyamm_paperdolls.zip`, copies the page, then runs `tools/pc_art/build.py`. |
| `deploy.sh` | The upload above. |

## Where the generated parts come from

- **Doll types and portraits:** `assets_dev/engine/data_tables/character_data.txt` and `doll_types.txt`, read with
  `tools/mm9_import_discovery/render_paperdoll_equipment_preview.py`. Each doll type 0-4 lists every portrait whose
  body art exists (`layers/t<type>b<id>_{body,fingers,lhand,rhand_hold,rhand_open}.png`, each layer placed on the
  350 x 756 canvas at the table's point). The type's own layers (`layers/t<type>_*.png`, the pack's `bench/` and
  `type<N>_*/` folders) come from its first portrait with a body and a background, as in the previewer. A portrait's
  label is its world and the table's note (or its body file).
- **Icons:** the packages of `assets_dev/engine/icon_packages.txt` (worlds before the engine), at 2x.
- **Feet masks:** `assets_dev/worlds/mm9/state/armor_foot_exclusions/doll_type_<N>.png`, enlarged to 2x. Armor lengths
  and the feet rules in `manifest.json`: `tools/mm9_import_discovery/mm9_armor_foot_exclusions.yml`.
- **Reference items** (the bench's ghost per slot, the pack's fitted example): MM9 Full Plate (10110), Helm (109),
  Studded Leather Belt (117), Walking Boots (132), Traveler's Cloak (122), named in `build_site.py`
  (`REFERENCE_ITEMS`); their files and points follow `complex_item_pictures.txt` (engine and MM9) and the game's
  suffix rules.

The generator of the 2026-11 site was lost; `build_site.py` was rebuilt on 2026-12-20 from that site's data and
pack. Built with the character table of that date it gives the same bench data, the same 511 layer files and the
same 150 pack entries byte for byte, apart from the elf and MM9 portrait layers whose icons were repainted on
2026-12-15/16.
