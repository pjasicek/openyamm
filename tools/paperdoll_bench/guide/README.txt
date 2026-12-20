OpenYAMM paperdoll bodies and fitting bench

Open index.html for the explanation and the fitting bench.

The bench is a static page with no backend. To get the pixel checks, serve this folder from any web server,
for example:  python3 -m http.server 8000   (then open http://localhost:8000/)
or upload the folder as-is to any static host (nginx, GitHub Pages, ...).
Opened straight from disk (file://) the preview and dragging work, but browsers block the checks.

Folders type0..type4: each body shape in both right-hand poses, its masks and a fitted Full Plate example.
Folder bench/: the separate layers the bench stacks, plus reference items for every slot.
manifest.json, bench/data.json: canvas size, offsets and armor length limits.
