# Hesper ground items in 3D (lane GI, 2026-11-27)

**Done 2026-11-27:** 36 designs (13 implants, 23 Kreegan loot) built, painted, baked and installed; Meshy 36 Smart
Topology jobs, 180 credits, no retries. In game every Hesper item passes hover and pick-up on Kreegfall and D11.
Review: `output/hesper_hive/GI/review/index.html`.

The Hesper hive's item icons without a ground model (13 implants `hh_implant_*`, 23 Kreegan loot items `hh_kl_*`)
as 3D models lying on the ground, so no Hesper item draws the missing-model placeholder
([behaviour](../../../devdocs/GROUND_ITEMS_3D_BEHAVIOUR.md) §2). Lane record:
`level_generation/projects/hesper_hive/lanes/GI.md`.

## Route

MM9's ground-item route ([items_mm9_claude](../items_mm9_claude/README.md), whose scripts are copied here) with the
[3D ground item playbook](../items_claude/GROUND_ITEM_3D_PLAYBOOK.md)'s Meshy step for every design:

1. `python3 -I scripts/designs.py`: designs.json from the hive's `world/source/items.yml` (one design per unbound
   icon). Lengths: a Kreegan item takes its like-item's engine binding length; an implant MM9's icon rule (longest
   opaque side in logical pixels x 0.9). Rest: `pca_front` (the master's front face up) for flat and long items,
   `pca` for the ring and the cloak, standing for the helm, the greaves and the three draughts.
2. Masters: the icon's Codex master (`hesper_hive/art/ui/finished/<icon>_master.png`, `hhitem.py reference`); the helm
   and the greaves got a Codex three-quarter master (`hhitem.py master` + `codex`).
3. `scripts/meshy_batch.sh <design>...`: Smart Topology untextured, 5 credits each (`meshy_job.sh` logs each job in
   the hive's `SPENDING.md` as lane GI). Clay review: `scripts/plain_sheet.py <out.png>`.
4. `python3 -I scripts/pipeline.py [<design>...]`: prep (guides), `repack` (uv_atlas.py charts, Sparrow 3 x 20 s for
   these 512 atlases), the paint brief, Codex paint + material mask (8 sessions at once), registration, the bake and
   `review/final/<d>_*.png`. Blender runs through `tools/heavy.sh 16`.
5. The bake (`codex_texture.py`) adds a glow map to MM9's: saturated bright ember-orange or cyan paint that is not
   metal becomes emissive (the molten seams and cores, the implants' alloy lights).
6. `flock output/hesper_hive/world_install.lock python3 scripts/install_hh.py <design>...`: winding check,
   `tools/install_model.py --world-items --world hesper` (desktop cook), ledger.json, the lane-GI block of the hive's
   `world/world_items/items.yml` and `tools/item_model_shapes.py`; then the hive's `build.py` copies the bindings, and
   the Android cook (`tools/cook_models.py --profile android --only 'worlds/hesper/world_items/models/*'`).
7. In game: `python3 -I scripts/ingame_check.py` writes, under `output/hesper_hive/GI/ingame/`, a check scenario per
   place (every Hesper item dropped in front of the party; hover must name it without the placeholder text; interact
   picks it up), a drop scenario (grid, saved) and a screenshot tour (one close shot per item); run them with
   `scripts/run_scenario.sh <scenario> <label>` and `tools/run_game.sh --isolated ... --save ... --set
   debug.screenshot_tour_path=...`. `scripts/review_page.py` writes `output/hesper_hive/GI/review/index.html`.

The relics 11104-11113 have no icon of their own: they show their like-item's engine icon and draw its engine model.
