# MM9 decorations: coplanar overlay z-fighting inside the models (2026-12-17)

Pin review p11 (`output/pins_fb/p11_20261217/mm9_geometry_findings.md` F4 cause (a), ruling Q18 in `decider_1..3.md`):
bands, straps, planks and whole walls of MM9's ABC props lie in the plane of other triangles of the same model and are
drawn from the same side, so they flicker in the depth buffer (buckets, chests, baskets, wood bins, cages).

## What the models had

Two kinds, measured per mesh (each LOD on its own; the review's 0.37 for `coffinfancy` came from adding the LOD meshes,
which are never drawn together):

- **Back-to-back sheets in a double-sided material.** Thin walls (bucket staves, chest and basket sides, cage bars,
  the wood bin) are an outward and an inward sheet at the same place, and the props finish marks open pieces
  double-sided (`_2s`), so each sheet's back fights the other sheet's front: 0.3-0.5 of the area of `bucket01`,
  `chestrusty01`, `basket01`. Fix: those triangles move to the single-sided twin material (`bucket01` for
  `bucket01_2s`); each side then draws only its own sheet.
- **Overlays.** Bands and planks on a body: the triangle of the smaller connected piece moves out along its normal to
  0.5 engine units off its partner's plane; corners move per position, so welded neighbours follow and no crack opens.
  Where that would leave the model's box (a band on the outermost face, a plank on top), the partner moves in
  instead: every mesh keeps its box, so the bindings' `height` scale, the base on the floor and the prop poses stay
  as they were. A push that would turn a triangle over (a thin closed part pushed through itself) is dropped. Exact
  duplicates are deleted; where neither side has room, a single-sided triangle wholly covered by opaque same-facing
  triangles in front of it is deleted.
- A round that does not lower the fighting overlap (a push into another plane) is undone.
- **Left:** `mm9_deco_cards` (a fan of five cards 0.2 units tall in all, tops 0.03-0.04 apart, partly overlapping)
  and `mm9_deco_key2` (a flat key 1.3 units tall, plates 0.05-0.19 units over the shank): no room for the gap inside
  their boxes and nothing wholly covered. Both are in the gate's `EXEMPT` and printed on every run.

Blended triangles (the flame cards of braziers and torches) test depth but do not write it
(`engine/render/ModelRenderer.cpp` BlendState), so two of them never fight; the review's 0.07-0.10 for braziers and
torches was only those cards. Their remaining flicker is causes (b)-(c) of F4 (bases and backs flush with floors and
walls, the `prop_pose` lift of ruling Q18).

## Tools

- `tools/mm9_import_discovery/glb_overlay_zfight.py`: the measure and the fix (module).
- `tools/mm9_import_discovery/fix_glb_overlay_zfight.py <source.glb>... --out-dir <dir> [--install]`: fixes source
  GLBs and installs each with `tools/install_model.py --world mm9` after `check_winding.py`.
- `tools/mm9_import_discovery/check_glb_overlay_zfight.py`: the gate over the installed MM9 decorations (exit 1 when a
  model's fighting overlap is 1 % or more of a mesh's area; tolerance 0.3 engine units; scale from the bindings).
- The shared props finish step (`../mm9_isleofashes_claude/scripts/finish.py`, used by every `mm9_*_claude` props
  project) runs the fix on each export, so a rebuilt prop keeps it.

The 0.5-unit offset is above the indoor depth step (near 1, far 50000, D24: about d^2 / 16.7M, 0.24 at 2000 units,
0.95 at 4000) out to about 2900 units.

## This pass

- 206 of 601 MM9 decoration sources had a fighting pair. 196 were fixed and installed with `tools/install_model.py
  --world mm9`; each one passed `check_winding.py`. The other 10 had nothing the fix could improve and keep their
  original source: `cards` and `key2` (exempt), and `clansoldierhelmet`, `sconce2`, `farmerplow`, `minelantern`,
  `minelantern02`, `minelantern02plain`, `sconce1` and `sconce1torch` (each under 1 %).
- Gate over 1 % at 0.3 units: 76 models before, 0 after, not counting the two exempt models. The highest after the
  pass are the weapon racks, at 0.009-0.010 (from 0.020).
- 25 triangles deleted, 38 single-sided twin materials added, and every model height unchanged. Four boxes moved on
  x/z: `desk03` and `desk03b` 0.30 units, `bluesconce` 0.30 and `podium01` 0.03.

`work/` (not tracked):
- `originals/`: the 206 sources before the pass.
- `fixed/`: the 196 installed results.
- `fixed_list.txt` (candidates) and `fixed_list_final.txt` (installed).
- `fix_log.txt`, `install_log.txt`.
- `gate_before.*`, `gate_after.*` and `before_after.txt`.
- `render_*.png`: before/after renders made with `scripts/d24render.py out.png <units per metre> <distance>
  <label>=<glb>...`, a textured software render with the indoor view's 24-bit depth buffer (near 1, far 50000).
