# Lane K2b: concept art for Vharakesh (map 2)

Owner: a Claude agent of the Hesper program. Model: lane K2 (`lanes/K2.md`, `concept/kreegfall_art/`). Output:
`concept/map2/art_src/` (one subfolder per batch, tools beside them), WebP copies at 1200x800 in `concept/map2/art/`
(the design page picks those up), index `concept/map2/art_src/index.md`. All images from Codex image generation
through `level_generation/creatures/claude_shared/codex_slot.sh` (at most 4 images per brief, 4 briefs at once,
effort medium). No heavy jobs. Look: DECISIONS.md H-68..H-71.

## State

2026-11-25: all deliverables done; index at `concept/map2/art_src/index.md`. 42 accepted images (atlas, 12
landmarks, 3 sky stages, 1 material board, 25 key rooms of D08-D14) in 17 batches, 6 of them regenerated once
(atlas, l02, l07, d10_a, d10_d, d11_a, d11_c; first attempts kept). WebPs in `concept/map2/art/`; design page rebuilt.
Lane idle unless a builder asks for a paint-over or a new camera.

## Done

- Tools in `concept/map2/art_src/`: `make_briefs.py` (all briefs), `run_batch.sh`, `contact_sheet.py`,
  `export_webp.py` (accepted version of each image to `../art/*.webp`, sky strip), `map/render_layout.py`.
- `map/`, `map_v2/`: layout render and the atlas. `shelf_a/`, `shelf_b/`, `fix_a/`, `crown/`: twelve landmarks.
  `sky/`: storm, eclipse, cleansed as one view (stages 2-3 are edits of stage 1). `materials/`: the three new tiles.
- `d08/` ... `d14/` (+ `d10_v2/`, `d11_v2/`): the paint-target rooms each K3b plan names (D13: a, c, d, e).

## Next

- Paint-overs of block-out captures on request, with these as style targets.
- If wanted: D13's galleries, D12's observatory, D14's Court of Husks; a darker l07; the Gap canyon in the atlas.
- Position mismatches for the layout lane (D08, D09, D10 cells: plan vs design.py) are listed at the end of the index.

## Requests

(none)
