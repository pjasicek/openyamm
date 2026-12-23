# Handoff `mm8_m464_opus`, MM8 vampire townswoman (2026-12-23, INSTALLED, waiting for the user's look)

Contract: `../opus_wave/BRIEF.md` and `../opus_wave/ASTRA_TIPS.md` (binding), the last entry of `../opus_wave/lead_messages/mm8_m464.md`.
Design, donors, findings, regression case: `README.md`. `P` = this folder.

## State

- STOP A passed twice; shape, clips and UVs are FROZEN (`work/frozen/`). Never run `uv.py`, `low.py` or `remake.sh` again.
- Baked, painted (Codex over own renders), three tiers, LOD1-3, candidate tested in the game.
- Current state of the files: `export/mm8_m464.glb` is build e8 (`work/logs/final_e8.out`, all gates in `work/logs/last_e8.out`), game shots `review/ingame/e8_*`, installed model with the same camera `e0_old`. The other boards in `review/stopB/` show the state of STOP B.
- The lead's answer to STOP B (03:32): all accepted but head and LOD3. Done since: hair per tier with a second mask, own hair and brow paint, fringe moved, scratch, fingertips, silver
  thread, LOD2-3 with closed faces. Accepted 23 December 06:33 with one last touch of the face paint, then installed.
- `work/before_install/` holds the verified backup (`backup.py`, 23 December 04:58); binding and `alias_check.py` tried on a copy: only the three rows change, no aliases in MM8's file.
- Installed 2026-12-23 08:00 with `scripts/install.sh` (log `work/logs/install.out`): model through `tools/install_model.py`, three rows in MM8's `actors.yml`, parsed comparison clean. Shots of the installed
  files: `inst_shots.sh new` (`review/ingame/inst_new_*`), old model before it `inst_old_*`, sheet `installed_sheet.py`. Records: `records.py` (run once). `work/keep_e7/` holds the face paint before the last touch.
- A full model cook by another session can put an old model back: `python3 ../opus_wave/cooked_check.py` must not list `mm8_m464` as STALE; if it does, run `tools/install_model.py` again.
- REDUCED 2026-12-23 after the lead's word (model only, `actors.yml` untouched, `cooked_check.py` ok): lighter LOD2, LOD3 and shadow meshes, LOD0 byte for byte as before, LOD1 6,477 -> 5,955. The installed file is
  `work/reduce/final2/mm8_m464.glb` (LOD1 lighter since the second install, 2026-12-23), NOT `export/mm8_m464.glb`: a rebuild or `install.sh` brings the heavier mesh back, run `scripts/reduce/final_m464.sh` afterwards. Backup: `work/reduce/before/`.
  To go back: `../opus_wave/shared.sh python3 tools/install_model.py P/work/reduce/before/source/mm8_m464.glb --world mm8`. Details: README, "Reduction".
- Still open for the lead: the regression case in README. Meshy credits used: 0 of 60; Codex pictures 34.

## Chain (each step reads the one before)

| Step | Script | Writes |
| --- | --- | --- |
| Final mesh with normals and weights | `prep.py` (checks itself against the frozen layout) | `work/final.npz` |
| UVs (frozen) | `uv.py`, `uv_check.py` | `work/geo_Body.npz`, `work/geo_Head.npz` |
| Detailed mesh for bakes and views | `high_blend.py` (Blender) | `work/high.blend` |
| Bake normal and AO | `bake.py Body` or `Head` (Blender, 8 GB) | `work/{Body,Head}_{normal,ao}.png` |
| Relief alone | `relief.py <out>`; with paint `relief.py <out> paint` | picture |
| Views to paint over | `repaint_views.py <set...>` (Blender) | `work/repaint/<set>_<view>.png`, `views.json` |
| Painting | `codex_repaint.sh <set>`; rules in `references_repaint/CODEX_BRIEF.md` | `references_repaint/<set>_<view>.png` |
| Check of a painting | `pair.py <set>`, `marks_view.py` (face features) | `work/tmp/pair_<set>.png` |
| Hair paint | `hair_paint.py` (again after a change of hair or fringe), `face_paint.py` (called by `compose.py`; `compose.py head` does the head alone) | `work/repaint/hair_flow.npz` |
| Projection | `project_paint.py [Body or Head]`; `face_marks.json` moves painted face features onto the mesh | `work/repaint/paint_*.npz` |
| Runtime maps | `compose.py` with `tune.json` | `work/maps/`, `ramps.json` |
| Everything after it | `final.sh` (or `final.sh nomaps`); always in full, the LODs come out slightly different each time | `export/mm8_m464.glb` |
| Candidate | `candidate.sh`, then `stopb.sh <name>`: all game shots and all gates | `work/cand/`, `review/ingame/<name>_*` |

`final.sh` = `build.sh` (maps, `export.py`, tiers) + `lods.py` (budget per part) + `far_maps.py` (own UVs and maps for LOD2-3) + `cover.py` (turned copies of the few
faces one could look through) + `check_glb.py`. Checks: `holes.sh`, `verify_glb.py`, `wax.py`, `weak.py`, `v.sh` (textured review in Blender).

`P/py <script>` runs a numpy step, `scripts/anywhere.sh <command>` runs on the server or here.

## Install (done) and undo

`bash P/../opus_wave/shared.sh bash P/scripts/install.sh` (run): backup is there (back again with `restore.py`), installs
`export/mm8_m464.glb` with `tools/install_model.py`, binds the three rows with `bind.py`. Then shots without `--cand`, the row in `astra_prompts/README.md`, README.

## Traps

- The painter puts the trouser embroidery on the outer side, as the master has it. My raised strip was on the inner side by a sign; it is gone from the detailed mesh, the
  relief of all embroidery comes from the paint (`compose.py`). The dense UV strip was on the outer side from the start.
- Codex shifts face features by 7 to 12 pixels: `face_marks.json` holds matched points, and enough fixed ones, or the warp runs away at the ears.
- `ingame.py` uses `console` steps; typing into the console fails when the PC is loaded.
- Pictures: always render under a new file name; a view that is not finished yet leaves the old picture of that name in place. `export.py` writes `work/lod0_base.glb`, `build.sh` makes `lod0.glb` from it.
- Skin no painting ever saw (under the chin, middle of the nape) is filled in `compose.py`; the relief map must be cleared there too, or the edge stays as a line.
- `hip_solve()` in `clips.py` is pinned to the accepted pose (`PIN = (-10, -12)`). `fingers()` corrects the reversed roll of the last little-finger bone once.
- `work/tmp/z*.py`, `y*.py`, `x*.py`, `w*.py` are patches already applied; never run them again. `work/` and `review/` are git-ignored: do not delete them.
- `relief.py` without `paint` shows grey: that is no fault.

## Binding (three rows 49-51, `scripts/bind.py`)

`stride_length: 1.1411`, `run_stride_length: 2.1425`, look `max_yaw_degrees: 45` and `min_pitch_degrees: -20`, `attack_melee` and `attack_ranged` = `Attack`, blow at 0.48 s.
Scale, yaw offset and `scale_reference` stay. No other binding file uses the model.
