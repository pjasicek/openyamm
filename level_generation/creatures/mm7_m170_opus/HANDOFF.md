# Hand-off: MM7 Cleric of the Moon `mm7_m170` (installed 2026-12-23)

Read first: `../opus_wave/BRIEF.md` (contract), `../opus_wave/ASTRA_TIPS.md` (binding), `README.md` here. P = this folder.

## State

- **2026-12-23 16:00: lighter levels and shadows installed** (GLB only, `actors.yml` untouched; approved by the lead). A rebuild without `scripts/reduce/make_m170.sh` brings the heavier mesh back: README, "Reduced levels". Backup:
  `work/reduce/before/`, back with `scripts/reduce/install_reduced.sh back`. Do not run `scripts/install.sh` any more: it writes `actors.yml`, which holds newer changes of others.

- Done and installed (`scripts/install.sh`), short list of STOP B included. Nothing is open except the user's verdict. Backup of the old model, textures and rows: `work/before_install/`.
- After a new change: build as below, then `scripts/reduce/make_m170.sh`, then only `tools/install_model.py <glb> --world mm7`.

## Files

- Frozen, never rebuild: `work/geo_Head.npz`, `work/geo_Body.npz`, `work/rig.npz` (banner weights from `scripts/banner_curve.py`, all else as in `work/frozen/`), `work/high.blend`, `work/low.blend`, UVs (copies in `work/frozen/`). Never run `uv.py`, `low.py`, `rig_mesh.py`
  or `MESH=1`. Clips (`work/clips.npz`) may change: `scripts/clips.sh <Clip> ...`; the ones before the longer strides are in `work/before_stride/`.
- Paint: `references_repaint/` (Codex), `work/repaint/proj_*.npz`, `paint_*.npz` (joined by `merge.py`), `scripts/tune.json` (all colour settings), `maps.py` -> `work/maps/`.
- `export.py` + `hemcap.py` + `work/hemcap.npz`: the GLB and the small closures.

## Commands (`LOCAL=1` runs on this PC, otherwise the server)

1. `scripts/build.sh [compose]`: paint -> maps -> `work/lod0.glb` (compose: without the merge; 4 min).
2. `M406=403,404,405 bash work/final4.sh <name>`: maps, LODs, candidate, checks, pictures, all game shots (15 to 20 min; second argument `nobuild` skips the maps).
   After a change of `export.py`, `lining_fit.py` or `build_far.py` alone: `bash work/f1.sh <name>` (LODs, candidate, checks, LOD shots, frozen Death frames, holes), then
   `bash work/inst.sh <name> --cand` (all other game shots; without `--cand` the installed files, `--old` the backup) and `bash work/strips.sh`. The installed build is run `h2`.
3. `python3 scripts/game_sheets.py <name>`: comparison sheets. `LOCAL=1 bash work/seegate.sh export/mm7_m170.glb LOD0 exp`: holes, per LOD.
4. `scripts/view.sh <out> <tiers> clip:frame:az:el:x,y,z:size ...`: textured pictures; `scripts/view_mag.py`: the same on magenta (shows holes).

## Traps

- Game tours: `ingame2.py` uses the tour's `console` step. Typed text needs the window focus and fails on a busy PC; the screenshot tour freezes the game, so nobody falls in it.
- `gait_gate.py --set scale=97` is ignored by the tool: use `scripts/gait_scaled.py <glb> 1.43 1.87`.
- Under load a picture run can outlast a time limit and leave the old picture in place: check the file's time.
- Stopping a local job does not stop its part on the server (`../opus_wave/on_server.sh ps -eo pid,args`, then kill the exact PID).
- Culled pictures show false spikes on open cloth; check without culling before changing a mesh.
- The masters show a lion helmet; the sprite (pleated cap, gold band, moon on a stem) rules.
- `check_glb.py` FAIL on weights means the engine refuses the whole model ("joint weights must sum to one") and the monster is invisible. LOD1 has eight influences in two sets.
