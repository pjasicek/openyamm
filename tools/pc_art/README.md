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

Start with a **local copy** of the static fitting bench. The existing site supplies `index.html`, `bench.js`,
`bench.css`, `layers/` and `openyamm_paperdolls.zip`. Run from the repository root with Pillow, NumPy, SciPy,
PyYAML and the source HUD art available. The browser check needs Playwright and installed Google Chrome.

```sh
rsync -a server:/var/www/oyeditor/paperdoll/ output/pc_bench/site/
python3 -B tools/pc_art/build.py output/pc_bench/site
uv run --with playwright python tools/pc_art/test_site.py output/pc_bench/site
python3 -m http.server 8899 --bind 127.0.0.1 --directory output/pc_bench/site
```

Open <http://127.0.0.1:8899/#portraits>. The build replaces its marked section of the local index and writes
`pc/`. It verifies both published masks per shape against live table offsets and art. For a release, sync
`pc/` first, then the index. Run the same browser check with the public URL in place of the local directory.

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
