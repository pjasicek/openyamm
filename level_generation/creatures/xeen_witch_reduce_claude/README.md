# Xeen Witch (`xeen_witch.glb`) triangle reduction: kept (no useful gain), 2026-12-01

Brief: [xeen_reduce_20261201/BRIEF.md](../xeen_reduce_20261201/BRIEF.md) (no-retexture branch, face exact, robe and mane
on the pose-aware route). Lease `xeenreduce:witch` (owner `xeen-reduce-witch-toad-20261201`, released at the end); the
creature's own lease was free. `../xeen_witch_claude/` and `../xeen_tiers_claude/remake_b/` were only read. No Meshy, no
credits. **Nothing exported or installed; the installed model stays as it is.**

## Source

- Installed `assets_source/worlds/xeen/models/xeen_witch.glb` (sha256 `1eb30570…`): the project export
  (`../xeen_witch_claude/export/xeen_witch.glb`, `fa0d32d8…`) plus the remake_b skins `witch_d`, `xcov_a-c`. LOD0
  primitive, vertex attributes, skin and all nine clips are byte-identical between the two (`scripts/geo_same.py`). The
  seven skins share one mask image; only the ramps differ.
- Copies in `work/before/`: installed source, the `assets_dev` runtime copy, the project export, the staff (unchanged).
- Counts: source LOD0 9,644 / 4,815 / 2,403 / 1,202; runtime (installer back-face split) LOD0 **11,923** (2,279 reversed
  copies: robe 977, mane cards and tatters 1,072, other 230).

## Protected share (measured first)

`scripts/analyze.py` (pieces by welded position, dominant joint) and `scripts/make_sets_witch.py`:

| Kept exactly | faces |
|---|---:|
| face (shell above 1.45 m, in front of z 0.15: nose, lips, mouth, cheeks, chin, throat) | 1,304 |
| horned mask and jaw frame | 873 |
| pieces of up to 80 faces (mane cards, eyes, fangs, beads, studs, spikes, tatters) | 2,193 |
| hands and fingers (staff grip) | 1,412 |
| neck seam, soles, hand/staff contact over every clip (2.5 cm, staff surface sampled every 1 cm) | 199 |
| **total** | **5,981 of 9,644 (62 %)** |

Set `b` (`OPEN_SMALL=1`) also cut the open mane cards and tatters (outline locked by mpqem's open-border rule):
kept 4,263. The witch build had already cut the Smart Topology mesh from 13.0k to 9.6k with head and hands protected,
so the robe, legs and boots are lean.

## Ladders (`scripts/mpqem.py`, pose-aware, exact source vertices; `MP_AUDIT=1 MP_W5=4`, texture guard over all 7 skins)

Limits for 1.84 m: p99 <= 5.52 mm, max <= 27.6 mm, IoU >= .98, SSIM >= .93 (`compare_ladder.py`). Runtime count = the
step swapped into the installed GLB and run through `tools/model_backface_split.py` on a scratch copy
(`scripts/runtime_count.sh`; reproduces the installed 11,923).

| ladder | groups | step | source LOD0 | runtime LOD0 | p99 / max mm (worst) | IoU / SSIM | result |
|---|---|---|---:|---:|---|---|---|
| a | robe ladder; legs .6, boots .6, cuffs .7, arms .7, panel .75 | r60 | 8,504 | 10,551 (-11.5 %) | 6.28 / 30.0 (Death:60) | .993 / .996 | fail |
| a | | r50 / r40 | 8,370 / 8,276 | 10,346 (-13.2 %) / – | 7.21 / 34.2, 12.5 / 57.8 | | fail |
| b | every group .5, cards .5, distance guard 4 mm | DMAX4 | 8,952 | 11,089 (-7.0 %) | 2.13 / 17.0 | .997 / .997 | pass |
| b | distance guard 6 mm | DMAX6 | 8,528 | 10,593 (**-11.2 %**) | 4.01 / 19.0 | .995 / .996 | pass (best) |
| b | distance guard 8 mm | DMAX8 | 8,220 | 10,230 (-14.2 %) | 5.54 / 17.8 (Death:51) | .992 / .995 | fail |
| b | 7 mm, legs 10 mm, legs .4 | DMAX7 | 8,296 | 10,333 (-13.3 %) | not run (below 15 %) | | – |

Per-group error of ladder a r60 (`scripts/err_np.py`, dropped source vertices at 10 Hz): p90 7-8 mm on robe, legs and
boots already at the gentlest step. The open mane cards give almost nothing (1,569 -> 1,461 at 8 mm): 84 cards, 1,585
faces, only 236 interior vertices.

No passing step reaches 15 % (best -11.2 % runtime, -11.6 % source). Stop rule: **kept (no useful gain)**. A cut of
about 15 % would need the face, mask or fingers, which the brief keeps exact.

## Files

Scripts: `analyze.py`, `make_sets_witch.py`, `skin_textures.py` (every skin baked with `claude_shared/tier_textures.apply`),
`mpqem.py` (Xeen main: node, kept primitives, all-skin guard), `run_mp.sh`, `reduce_ladder.py`, `compare_ladder.py`,
`err_np.py`, `swap_mp.py`, `runtime_count.sh`, `label_view.py`, `montage.py`, `geo_same.py`, `glb_meshes.py`.
Logs `work/mp_{a,b,b6,b7,b8}.log`, `work/selection_{a,b}.json` (b: r4/r6/r8 = DMAX 4/6/8), sheets
`review/ladder_sheet_{a,b}.png`, set renders `review/lab_sets_a_sheet.png`, `review/lab_pieces_sheet.png`.

Replay: `REA_GLB=$PWD/work/before/xeen_witch.glb REA_NODE=Witch blender -b -P scripts/import_source.py`;
`REA_PROTECT=B_Head blender -b -P scripts/dump_mesh.py`; `scripts/analyze.py work/before/xeen_witch.glb Witch`;
`scripts/skin_textures.py work/before/xeen_witch.glb Witch work`; `OPEN_SMALL=1 scripts/make_sets_witch.py b`;
`SETS=b MP_NODE=Witch MP_AUDIT=1 MP_W5=4 MP_GROUPS=1:0.5,2:0.5,3:0.6,4:0.5,5:0.5,6:0.6,7:0.5,8:0.5
MP_SEAM_GROUPS=0,1,2,3,4,5,6,7,8 MP_DMAX_MM=6 MP_PFX=b6_ scripts/mpqem.py work/before/xeen_witch.glb 0.5`.
