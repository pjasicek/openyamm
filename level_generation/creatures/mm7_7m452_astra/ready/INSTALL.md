# Install list, mm7_7m452 (goblin man with billhook, monsters 439 to 447 and Rise of Baa 14245 to 14253, nine looks)

The lead installs. Nothing here is installed yet. All commands from the repository root; `D=level_generation/creatures/mm7_7m452_astra`.

1. Back up into `$D/work/before_install/`: `assets_source/worlds/mm7/models/mm7_7m452.glb`, `assets_source/worlds/mm7/models/mm7_7m452_billhook.glb`, `assets_dev/worlds/mm7/models/mm7_7m452.glb`, `assets_dev/worlds/mm7/models/mm7_7m452_billhook.glb`, `assets_dev/worlds/mm7/models/actors.yml` and `assets_dev/engine/layers/rise_of_baa/actors.yml`.
2. `(cd $D/ready && sha256sum -c sha256.txt)`
   - `mm7_7m452.glb` `5c0ea84fc501cbe51b9b0b47cf94c441773316b7fa39d3201bce7352cb17bacc`
   - `mm7_7m452_billhook_astra.glb` `e4df4c6f9938c4afaa81a9122fd5f3d4091d374f804f701fc38ae2a7d908f728` (a new file name; the old billhook is no longer used by these rows)
   - `actors_rows.patch` `5c64809c09489f3cb7a7af2ae9e2c75e8fcda3ac1a7ddfb5dae75b344ff12591`

   Triangles: Goblin 11,368, Goblin_LOD1 3,494, Goblin_LOD2 1,446, Goblin_LOD3 823, Goblin_Shadow 1,189, Goblin_LOD1_Shadow 990, Goblin_LOD2_Shadow 590, Goblin_LOD3_Shadow 345. Billhook: Billhook 562, Billhook_LOD1 281, Billhook_LOD2 139, Billhook_LOD3 66.
3. `tools/heavy.sh 8 python3 tools/install_model.py $D/ready/mm7_7m452.glb --world mm7`, then the same with `$D/ready/mm7_7m452_billhook_astra.glb`. Both together with the rows: the new clips need the new billhook, its grip and the clip `Attack`.
4. Right after it the rows, nine in each of the two files. `assets_dev` files are hard links: `patch --dry-run -p1 < $D/ready/actors_rows.patch` first (clean on 27 December 2026), then write each patched text as a new file and move it over `actors.yml`.
   If the dry run fails, the rows were changed meanwhile: take the values by hand: strides 1.49 (walk) and 2.10 (run), `attack_melee: Attack` with impact 0.8 s, look limits 30 / 15 degrees, attachment `worlds/mm7/models/mm7_7m452_billhook_astra.glb`; everything else stays.
5. After it: `tools/cook_models.py --verify`, the gait gate on the installed model, standing height with the hair (LOD0 1.761 m, LOD1 1.762 m, LOD2 1.766 m, LOD3 1.767 m, before the scale of the rows), one look in the game by day and in a dungeon.

Remaining flaws: `$D/HANDOFF.md`.
