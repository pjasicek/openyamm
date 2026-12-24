# Hand-off, mm7_m226 (bandit)

**State: installed 2026-12-24, finished.** The installed body is `export/mm7_m226.glb` (`export/SHA256SUMS`). No Meshy
credits were used. Frozen geometry, rig and clips: `work/frozen/`.

- Way back to the old model and rows: `python3 scripts/backup.py restore` (from `work/before_install/`, keep it; the
  restore has not been tried).
- Regression values for the lead: end of `README.md`.
- Install again after a change, on the lead's word only: `finish.sh <run>`, then `tools/install_model.py` for the changed
  file. `install_all.sh` now stops at its backup step on purpose: the backup holds the old model and is written once.
- Deleted to save disk, made again by `build.sh merge` and `finish.sh`: raster and paint caches, `work/cand/`, game
  runs.

## Lighter distance versions (2026-12-24)

- **Installed 2026-12-24** by the lead, who looked at it in the game. `export/`, `assets_source` and `work/reduce/*.glb` are the same files.
- Triangles LOD0 / 1 / 2 / 3: body 11,956 / 4,799 / 2,366 / 1,577, shadow 1,219 / 1,219 / 719 / 400, falchion 596 / 220 / 160 / 110. LOD0, LOD3, clips and rows did not change. How and why: `README.md`.
- Way back to the heavier levels (never tried): `python3 tools/install_model.py <file> --world mm7 --name <name>.glb` with `work/before_reduce/source_mm7_m226.glb` (name `mm7_m226`) and
  `work/before_reduce/source_mm7_m226_sword_opus.glb` (name `mm7_m226_sword_opus`), then the same two files to `export/`. The old scripts are there too. `work/before_install/` is another step: the model before the rebuild.
- The film frames are deleted; `scripts/reduce/films.sh` makes them again. The sheets are in `work/reduce/sheets/`.
- `lods.sh` and `finish.sh` now build the light levels.

## The finish after STOP B

- Skin warmer: `tune.json` (target 199,140,118) and a warm shade on skin in `compose.py`.
- Left palm to the thigh, fingers slightly curled: `palm()` in `clips.py`; it fades as the hand leaves the hold, so Hit,
  Attack, Death and Fidget begin and end in the same hold. Walk and runs keep their hand, only the fingers changed.
- Dark lines: the drawn scratches on the blade are gone and the engraved lines on the sheath are filled (`merge.py`).
- LOD2 and LOD3: the boot top is a closed ring that sits on the reduced shaft (`cuff()` and `hit()` in `lod.py`), the
  trouser leg ends inside it, and the crown of LOD3 is rounder.

## Watch for

- Never rerun `uv.py`, `uv_sword.py` or anything before `build.sh`: the UVs and the paint belong together.
- After a change to `clips.py` copy `work/clips.npz` to `work/frozen/clips.npz`: the export reads the frozen one.
- After any change: `build.sh merge` (its caches were deleted to save disk, it makes them again), then
  `finish.sh <run>`: far levels, candidate, game pictures, gates and `export/SHA256SUMS`.
- `mm7_m226_sword.glb` belongs to `rob_recruit` too: do not change it.
- `ingame.py --clip Attack` shows him standing; the attack is seen in the fight pictures (`--fight`).
- Earlier faults that must not return: the sword hand through the raised thigh in the death, dark steel, a blurred
  lower face, a mouth that turns into a dark blot at LOD2 and LOD3.
