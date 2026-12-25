# Install list, mm7_m410 (ready; the lead installs)

**The hold of 2026-12-24 is lifted** (user, 2026-12-25: "you can then install to assets_dev", after the triangle reduction). The lead installs. All commands from the repository root.

Triangles LOD0 to LOD3: body 11,267 / 3,900 / 1,500 / 840, shadows 1,200 / 1,000 / 600 / 350, dagger 306 / 95 / 75 / 39. Clip `Running` is a second name for `Jog`: with it every clip name of the old installed model is still there. Ids for a game run: 406, 407, 408 (`Thief A`, `B`, `C`).

1. Back up into `level_generation/creatures/mm7_m410_opus/work/before_install/`: `assets_source/worlds/mm7/models/mm7_m410.glb`, `assets_dev/worlds/mm7/models/mm7_m410.glb`, `assets_dev/worlds/mm7/models/actors.yml`.
2. Check the two exports:
   - `export/mm7_m410.glb` sha256 `d5edd2d22f893684ae495f6a5c3f24e250e6b97f6f0fcf0d2a1c1182452aba7a`
   - `export/mm7_m410_dagger_opus.glb` sha256 `53f51de05f1fec1ea75b7a26d6a18c5a1103ac03aea1078d1829b79a18f3dd4c`
3. `tools/heavy.sh 8 python3 tools/install_model.py level_generation/creatures/mm7_m410_opus/export/mm7_m410_dagger_opus.glb --world mm7` (a new file; the old `mm7_m410_dagger.glb` stays until nothing names it)
4. `tools/heavy.sh 8 python3 tools/install_model.py level_generation/creatures/mm7_m410_opus/export/mm7_m410.glb --world mm7` (replaces the old model)
5. Right after it, the three rows: `python3 level_generation/creatures/mm7_m410_opus/scripts/bind.py assets_dev/worlds/mm7/models/actors.yml level_generation/creatures/mm7_m410_opus/work/tmp/actors_new.yml`, look at the difference (only `Thief A`, `B` and `C`, as in `proposed_rows.yml`), copy it to a temporary name beside `actors.yml` and rename it (`assets_dev` files are hard-linked: never write in place). Steps 4 and 5 belong together: the new model shows one of two daggers, on the nodes `Dagger` and `Dagger_Sheathed`, and has other strides and another blow time. Scale (112.3), clip names and skins stay (Standing height 200.5 units at LOD0, 199.8 at LOD3).
6. Regression case: there is none for this model (searched in `game/` and `tests/`; `mm6_thief_actor_model_tiers_share_the_native_height` is the MM6 thief). If one is wanted, the values are in `README.md`, "For the lead: regression case".
7. After the install: `tools/cook_models.py --verify`, the gait gate on the installed model, one look in the game (draw, thrust, dagger back in the sheath). `bind.py` works on the old rows only and stops with an error if they were changed meanwhile.
