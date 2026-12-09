# Kore structures and set pieces (lane P, routes S and B)

Lane file: `level_generation/projects/web_world2/kore/lanes/P.md`; state: `lanes/P_STATE.md`. Copied in spirit from
Hesper's `hh_landmarks_claude` (lib/lm.py, the registry, the test field).

| Path | What |
| --- | --- |
| `lib/lm.py` | bpy helpers for BModel structures (flat convex faces, outward winding, planar UVs at one texel a unit by `SIZES`, long quads cut into strips) |
| `models/*.py` | one script a structure (hull wall modules, caps and rib; hedges; terrace rail, its sloped ramp modules; the Fall's sky panel); write `out/<name>.glb`. Not installed: Studio reads them through the hook |
| `kore_structures.py` | the registry (id, GLB, title, raise, footprint, use), placement helpers, and the texture stand-ins for lane T names the package lacks (automatic) |
| `hook.py` | swaps lane O's (and D's) stand-in shells for these GLBs by id; each map's `kore/maps/<key>/landmarks_p.py` calls `hook.apply(things, gen)` |
| `setpieces/*.py`, `_sp.py`, `_textures.py` | decoration models (route B): the fault tag in five mounts, the snow column, wave-0 boxes; write `export/` (`boxes/` for boxes); placeholder pictures in `textures/` |
| `models/wave1_structures.py` | wave 1's structures: ice block, lift house (door mesh `door`), halt, small and large glasshouses (meshes `frame`, `panes`, `door`), the breakable pane; the registry's `slots` let the hook add a small house's nine panes |
| `setpieces/wave1_rind*.py`, `wave1_kit_b.py` | wave 1's decoration models: the Rind's ice, fins, masts, dish (+ collision proxy), gate ring, frozen river; the rail; Blender-made kit props (scan emitter, specimen tubes, index lamp, spray valve, signal and beacon lamps) |
| `wave1.py`, `tools/wave1_boxes.py` | wave 1's names, sizes and rows; the generated binding block (`--projects`, `--no-boxes`; rows moved out by hand are left out) |
| `tools/p_heavy.sh` | lane P's gate in front of Kore's heavy slots: two lane-P heavy jobs at once; sub-workers (kit, items) share gate 1, the main worker has gate 2 |
| `tools/look.sh` | textured four-view strips of GLBs (`output/kore/P/previews/look_<name>.png`) |
| `tools/overlap_check.py <gen.py> [--fn f]` | the hook on a map's shells: pairs of models with faces in one plane, before a build |
| `tools/wave1_sheet.sh` | the test field's wave-1 sheet beside the views (`output/kore/review/P/wave1_testfield.jpg`) |
| `binding.yml` | the decoration rows lane W's build merges (numbers 5001-5999) |
| `testfield/` | the private test map `kr_pfield.odm` (9397, side 64): `gen.py`, `build.sh` (mount `output/kore/P/mount` only), `tour.py` + `capture.sh` |
| `tools/` | `build_structures.sh` (Blender in one Kore heavy slot), `install.sh` (winding check + `tools/install_model.py --world kore --root output/kore/root`), `preview.py` (workbench previews), `sheet.py` (painting beside capture into `output/kore/review/P/`) |

Rules the Studio build enforces, met here: faces at least 32 square units, no corner under 2 degrees, convex, at most
1,000 faces a mesh; no faces back to back or in one plane between neighbours (end caps, the hedges' `_ns` variants,
the rail between its posts); a model stands by the land under its middle (the hull pieces' `kr_pivot` face and the
hook's `raise` from the generator's `shell_top`/`gz`).
