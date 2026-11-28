# Lane GI: ground-item 3D models for every Hesper item (2026-11-27)

The user, with a screenshot of the magenta placeholder on a Hesper dungeon floor ("Get Reflex Mesh [missing 3D model
for item 11406 - please report]"): "no 3D models for the kreegan items maybe".

Work folder: `level_generation/props/items_hesper_hh_claude/` (scripts copied from MM9's
`items_mm9_claude`, the accepted ground-item route); review and in-game captures under `output/hesper_hive/GI/`.
Bindings: `world/world_items/items.yml` (this project), installed by `build.py`. Models through
`tools/install_model.py --world-items --world hesper`, under `flock output/hesper_hive/world_install.lock`.
Files touched outside the work folder: `world/world_items/items.yml`, `SPENDING.md` (Meshy rows, lane GI),
`assets_source/worlds/hesper/world_items/models/hh_*.glb` (new), their `assets_dev` cooks (desktop and Android).
Nothing of lanes ST, TP, SP, IL or HR.

## Log

- 21:3x started; registered here. HR holds its final packs for GI (HR.md 21:xx line).
- Found: 36 icons without a model (13 implants, 23 Kreegan loot); the 10 relics without their own icon (11104-11113)
  show their like-item's engine icon and draw its engine model (bindings resolve by icon, engine + world files merged,
  an icon bound twice fails), so they never show the placeholder; collar, crown, fang, ember and star-iron were bound.
  The 4 unused implant icons (hive_whisper, ichor_filter, rage_gland, soul_wick) belong to no item row.
- Route: MM9's ground-item route (items_mm9_claude scripts) on Meshy Smart Topology from each icon's Codex master
  (helm and greaves: a new Codex three-quarter master), Codex paint + material mask, registration, PBR bake, plus a
  glow map (ember-orange and cyan paint). The actor weapons (Harrower blades, Lancer, boss weapons) do not match the
  KL icons (new designs after the MM6-MM8 like-items), so none is reused.
- Meshy: 36 Smart Topology jobs x 5 = 180 credits (estimate 180, under the 300 stop line), no retries; SPENDING.md
  rows "GI" (total 2120 after). Clay review: every shape right.
- Paint + bake: 36/36 painted by Codex on the first try (guns too), 36 baked; registration left a view out on 9
  (bake tolerance). Hunter's Eye re-prepped with `rest: front_up` (PCA had laid the eye on its side), repainted.
- 22:29-22:38 installed under world_install.lock (orchestrator's go): 36 models into
  assets_source/worlds/hesper/world_items/models, desktop cooks by install_model.py, bindings in world/world_items/
  items.yml (lane-GI block, bounds by item_model_shapes.py) copied into assets_dev by temp + rename (no build.py:
  its --check showed other lanes' unfinished changes); Android cook of worlds/hesper/world_items/models/*
  (130 textures); `cook_models.py --verify` 39 models / 138 textures per profile, 0 problems;
  `item_model_shapes.py --check` all bounds current; unit tests `*Item model*` etc. 8/8.
- In game (build/game/openyamm, assets_dev): output/hesper_hive/GI/ingame/check_{kreegfall,d11}.yml pass, 51/51 items
  each (every Hesper row, relics included): hover names the item (artifacts by their unidentified name), never the
  missing-model text, and interact picks it up; no "has no 3D model" line in any run or tour log. Grid drops + tours
  (one close shot per item, HUD off) and empty-floor baselines for the crops.
- Review page: output/hesper_hive/GI/review/index.html (img/ beside it). HR: re-check the world_items pack bucket.
- Compromises: Hunter's Eye stands on its tendrils, eye up (its back half is painted orange too); flat armour lies
  on its back with neck and arm holes showing (as MM9's).
