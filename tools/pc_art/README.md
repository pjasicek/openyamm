# OpenYAMM character art tools

The public [equipment fitting bench](https://oyeditor.jasicek.net/paperdoll/) also hosts
[PC portraits](https://oyeditor.jasicek.net/paperdoll/#portraits) and
[paperdolls](https://oyeditor.jasicek.net/paperdoll/#paperdolls). The older internal reviewer lives in
`tools/paperdoll_review`.

Choose an example and download its starter ZIP. Paint the individual PNGs or the unlabelled portrait sheet.
Drop the result back on the tool. A drop on one tile assigns that slot explicitly. A batch uses filename suffixes.
The portrait draft follows you across examples. Each doll shape keeps its own draft. Export before leaving or
reloading the page. The ZIP lists missing files and never fills them with example art.

## Build and test

The whole site is built from the repository. `tools/paperdoll_bench/build_site.py` writes the fitting bench
(`index.html`, `bench.js`, `bench_data.js`, `bench.css`, `layers/`, `openyamm_paperdolls.zip`) from `assets_dev`
and then runs `build.py`, which adds these tabs. Run from the repository root with Pillow, NumPy, SciPy, PyYAML
and the `assets_source` submodule checked out (the selection diamond comes from it). The browser check needs
Playwright and installed Google Chrome.

```sh
python3 -B tools/paperdoll_bench/build_site.py --out output/paperdoll_bench/site
uv run --with playwright python tools/pc_art/test_site.py output/paperdoll_bench/site --captures output/paperdoll_bench/shots
python3 -m http.server 8899 --bind 127.0.0.1 --directory output/paperdoll_bench/site
```

Open <http://127.0.0.1:8899/#portraits>. After a change to these tabs alone, `python3 -B tools/pc_art/build.py`
(default folder `output/paperdoll_bench/site`) rebuilds them on the existing base: it replaces its marked section
of the index and writes `pc/`. It verifies both published masks per shape against live table offsets and art.
Publishing is `tools/paperdoll_bench/deploy.sh` ([its README](../paperdoll_bench/README.md)). Run the same browser
check with the public URL in place of the local directory.

## Data and limits

- `frames.txt` describes **texture numbers** 01–56, one per line. The MM9 PC portrait playbook informs the
  painting tips. Event usage comes from its `slot_usage()` helper. The frame table supplies the nod, shake,
  dodge and wake sequences. Speech and idle are illustrative. The HUD uses the gameplay ellipse, meter layout
  and selection diamond with simplified arc shading.
- Doll parts use the first fitting example per type, the character and doll tables and the native character
  screen layer order. The layout JSON records physical pixels measured right and down. Game table X is half
  the physical X and Y is negative half the physical Y. Shared files appear once in the ZIP.
- Try on lists every engine and MM9 armor, helm, belt, boots and cloak with fitted art for the shape. Files and
  positions come from `complex_item_pictures.txt` and the suffix rules of
  `tools/mm9_import_discovery/render_paperdoll_equipment_preview.py`; the build copies them to `pc/gear/`
  (about 120 MB, fetched only when chosen). "Show all on my doll" draws the artist's doll in every item of one slot.
- Match is the intersection of visible pixels divided by their union, before equipment or background.
  Any nonzero alpha counts. With the left hand empty the target is the fitting pack's published mask.
  Other left-hand poses use the assembled example. Overlap and color continuity still need visual review.
- No uploads, new game rows or automatic installs. Artists choose a prefix for sharing. A maintainer still
  assigns the character identity, filenames and gameplay bindings.
