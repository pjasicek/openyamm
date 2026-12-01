# Xeen jester (`xeen_jester.glb`, Mad Fool / Polter-Fool): triangle reduction, 2026-12-01 — **kept (no useful gain)**

Brief: [../xeen_reduce_20261201/BRIEF.md](../xeen_reduce_20261201/BRIEF.md) (no-retexture branch, geometry only). Lease
`xeenreduce:jester` (token in `LEASE_TOKEN.txt`); the creature's own project `../xeen_jester_claude/` was only read.
Source: the installed `assets_source/worlds/xeen/models/xeen_jester.glb` (sha256 b4a7e6cd57f2…, identical to
`../xeen_jester_claude/export/xeen_jester.glb`), copied with the `assets_dev` runtime copy to `work/before/`
(`work/before/SHA256SUMS`). Nothing was installed or changed outside this folder.

## Result

No step saves about 15 % without a visible change, so the model is **kept** as installed
(LOD0/1/2/3 10,046 / 5,022 / 2,511 / 1,252, no shadow LODs, six primitives).

| step (`work/mp_<step>.npz`) | guards | LOD0 | saving | error over every clip (p99 / max) | look |
|---|---|---:|---:|---|---|
| a r75 | 3 mm rest, 8 mm posed; cap 0.45, hands 0.7, boots 0.7 | 8,978 | 10.6 % | 1.97 / 11.6 mm | not rendered |
| c r50 | 4 mm rest, 10 mm posed; cap 0.35, hands 0.6, boots 0.6 | 8,742 | 13.0 % | 2.58 / 16.3 mm | cap points slightly more faceted at the bend |
| b r50 | 6 mm rest, 15 mm posed; cap 0.35, hands 0.55, boots 0.6 | 8,384 | 16.5 % | 3.96 / 18.6 mm | cap points visibly angular (straight segments, harder bends) from behind |

Why there is little slack: the body was already reduced in its own build (Smart Topology 15,868 -> 9,542 with head and
hands protected). Of the 10,046 triangles, 6,104 are kept exactly by the brief: face skin, lips, eyes, teeth, tongue
and the cap rim round the face (2,238), bells and small pieces (1,290), fingers (1,738), the palm faces within 3 cm of
a posed ball in any clip (233), the three balls (504) and the soles (101). The rest is the suit (1,312: it hardly moves
under any guard, 1,100 -> 1,050 at 3 mm), the cap (1,744), the palms and backs of the hands (687) and the boots (199).
Only the cap takes a real cut, and the cap's three points are smooth curved tubes that facet as soon as the cut
passes about 50 %.

Sheets: `review/jester_ladder_sheet.png` (textured Mad Fool skin: 3/4, back, cap from behind, face 3/4; installed |
c50 | b50), `review/jester_ladder_clay.png` (clay, same order). The face is pixel-identical in every step (kept faces).
`review/sets_a.png`, `review/sets_a_head.png`: the keep set (blue face, dark-blue rim, purple fingers, red ball contact,
brown bells, black balls) and the groups (yellow cap, green hands, cyan boots, grey suit).

## Scripts (copies from `../xeen_archer_reduce_claude/scripts/`, see its README)

`make_sets.py` (keep set and groups from the region mask, pieces, dominant bones and ball contact),
`mpqem.py` (pose-aware vertex-removing collapse, 192 poses, texture, chart, rest and posed distance guards),
`evaluate.py` (error over every clip), `swap_mp.py`, `review_render.py` + `render_batch.sh` (Blender, heavy slot).

```sh
G="../claude_shared/gltf_venv/bin/python -W ignore"
$G scripts/make_sets.py a
MP_DMAX=0.004 MP_DMAX_POSED=0.01 MP_GROUPS=1:0.35,2:0.6,3:0.6 SETS=a $G scripts/mpqem.py work/before/xeen_jester.glb Jester 0.5 c
$G scripts/evaluate.py work/before/xeen_jester.glb Jester work/mp_c_r50.npz
$G scripts/swap_mp.py work/before/xeen_jester.glb work/mp_c_r50.npz work/lod0_c_r50.glb Jester
scripts/render_batch.sh work/render_jobs_1.json
```

The `lodrepair/` copy of the LOD playbook scripts was prepared but not run (no candidate).
