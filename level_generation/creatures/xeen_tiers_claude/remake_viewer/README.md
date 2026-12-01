# Xeen model remake viewer

One page for every Xeen model installed by the 2026-12-01 remake (devdocs/xeen/MODEL_REMAKE_PLAN.md §8). It shows:
- the new bodies, rebind copies, reskins and attachments, plus the older attachments those monsters wear;
- each monster bound to a model, with its skin and attachments;
- skins (KHR_materials_variants), clips, LOD1–3 and the shadow LODs;
- triangle counts per LOD, and the review sheets.

```sh
python3 level_generation/creatures/xeen_tiers_claude/remake_viewer/build_manifest.py   # after any install
python3 level_generation/creatures/claude_shared/serve_review.py 8912 &                # from the repo root
# http://127.0.0.1:8912/level_generation/creatures/xeen_tiers_claude/remake_viewer/index.html
node level_generation/creatures/xeen_tiers_claude/remake_viewer/check.mjs <that url>   # headless self-test
```

- **Triangle counts** come from the installed GLB in `assets_dev`, so they include the installer's flipped copies of
  double-sided faces (`tools/model_backface_split.py`). The source count is shown under them where it is lower.
- **Source GLBs.** The page draws the source GLB from `assets_source`, because the installed one points at `.oytex`
  textures that a browser cannot read.
- **LODs.** LOD and shadow meshes are the `openyamm_lods` and `openyamm_shadow_lods` lists in the LOD0 mesh's extras. The
  page draws them on the LOD0 node and skeleton. An attachment without that level stays at LOD0.
- **`--since`** (default `2026-12-01`) picks the models by install time. `GROUPS` and `SHEETS` in `build_manifest.py`
  sort them and link their review sheets.
