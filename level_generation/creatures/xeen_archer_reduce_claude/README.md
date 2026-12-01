# Xeen archer (`xeen_archer.glb` + cape and hood attachments): triangle reduction, 2026-12-01 — installed 2026-12-01

Brief: [../xeen_reduce_20261201/BRIEF.md](../xeen_reduce_20261201/BRIEF.md) (no-retexture branch: geometry only; UVs,
textures, `xarch_a/b/c` variants, region masks, ramps and clips unchanged). Lease `xeenreduce:archer` (token in
`LEASE_TOKEN.txt`); `../xeen_archer_claude/` was only read. Rows: Evil Archer (A), Evil Ranger (B), Elite Ranger (C).

Sources: the installed `assets_source/worlds/xeen/models/xeen_archer*.glb`, byte-identical to
`../xeen_archer_claude/export/`; copied with the `assets_dev` runtime copies to `work/before/` (the rollback sources,
`work/before/SHA256SUMS`). Bow (972) and arrow (378) are not touched.

## Result (export counts; the cook adds about 105 back-face copies to the body)

| GLB | installed LOD0 / 1 / 2 / 3 | candidate LOD0 / 1 / 2 / 3 | candidate file |
|---|---|---|---|
| body `xeen_archer` | 11,868 / 6,184 / 3,156 / 1,675 (shadow 11,868 / 5,992 / 2,964 / 1,483) | **9,708** / 5,046 / 2,618 / 1,403 (shadow 9,708 / 4,854 / 2,426 / 1,211) | `export/xeen_archer_p10r60.glb` |
| `xeen_archer_capetop` | 1,896 / 1,390 / 648 / 202 | **674** / 228 / 114 / 56 | `export/xeen_archer_capetop.glb` |
| `xeen_archer_capelow` | 2,396 / 756 / 124 / 54 | **478** / 240 / 120 / 60 | `export/xeen_archer_capelow.glb` |
| `xeen_archer_hood` | 1,568 / 724 / 268 / 80 | **778** / 392 / 196 / 94 | `export/xeen_archer_hood.glb` |

LOD1-3 of the body include the 192-triangle bowstring copy (`string_lods.py`). Descriptor at LOD0: tier A (body, bow,
arrow) 13,218 -> 11,058 (-16 %); tiers B/C (plus hood and both capes) 19,078 -> 12,988 (-32 %).

Every LOD0 vertex of every candidate is an installed vertex (positions, normals, UVs, joints, weights byte for byte;
only index buffers change). The capes' and hood's LOD1-3 are subsets of the same vertices too (UVs exact).

## Route

1. **Sets** (`scripts/make_sets.py a`, picture `review/sets_a.png`, `review/sets_a_head.png`). Exact: the face (every
   head-set face outside a back/top cranium box: eyes, lids, brows, nose, mouth, ears, jaw, chin, neck; 2,835), the
   seam between the head and body sets (33), fingers (1,714), the bowstring (192), pieces of up to 80 faces (16 quiver
   arrows, buckle: 714), soles (133) and the grip contact (529: hand and forearm faces within 2.5 cm of the posed bow or
   arrow at 10 Hz in any clip). Groups: cranium (hair, 556) 0.7, palms and backs of the hands (461) 0.7, boots above
   the soles (387) 0.6, the rest (torso shell with arms, capelet, jerkin, legs, quiver, strap, belt: 4,314) at the
   step ratio.
2. **Body cut** (`scripts/mpqem.py`, the Imp/Highwayman pose-aware vertex-removing collapse, generalised: any node,
   texture guard from the GLB's own base-colour and region-mask images, chart guard on): 152 poses (every clip at
   10 Hz), plus two new guards, a rest distance cap (removed source vertices to the new fan and samples of the new faces
   to the source surface; `MP_DMAX`) and the same in every 4th pose (`MP_DMAX_POSED`). The body was already cut once in
   its own build (Smart Topology 15.5k -> 11.7k, head and hands protected), so the slack is small:

   | step | rest / posed cap | LOD0 | saving | p99 / max over every clip |
   |---|---|---:|---:|---|
   | a r70 (no distance cap) | - | 10,112 | 14.8 % | 4.93 / 16.6 mm (8 mm at rest on the collar) |
   | d3 r70 | 3 mm / - | 10,336 | 12.9 % | 5.02 / 40.3 mm (Death, jerkin front) |
   | d5 r60 | 5 mm / - | 9,708 | 18.2 % | 4.91 / 16.6 mm |
   | **p10 r60 (picked)** | **5 mm / 10 mm** | **9,708** | **18.2 %** | **4.66 / 16.4 mm (AttackRanged 0.9 s, left shoulder blade)** |
   | p10 r50 | 5 mm / 10 mm | 9,672 | 18.5 % | 4.70 / 16.4 mm (guards stop it) |

   Limits (Highwayman batch, 1.80 m): p99 5.40, max 27.0 mm. `scripts/evaluate.py` measures both ways on the posed
   meshes (source vertices of cut faces to the candidate surface, 7 samples per new face to the source surface; exact
   point-triangle distances within the same connected piece).
3. **Body LODs** the way the installed file was built (`scripts/build_body.sh`): `swap_mp.py` -> `tools/build_actor_lods.py`
   (LOD1, shadows) -> the archer's `shrink_shadow_lods.py` -> `carry_variants.py` -> LOD playbook `repair.py`
   (`lodrepair/`, r25_12 accepted: LOD1 0.5/5.0, LOD2 2.3/6.5, LOD3 5.1/7.0; `verify_far_only.py` OK) -> the archer's
   `string_lods.py`. Clips are the installed bytes (they already carry `floor_fix --raise Death`).
4. **Capes and hood** (rigid; `scripts/make_sets_rigid.py`, `MP_RIGID=1`, rest only): LOD0 with the texture and chart
   guards and a 2 mm distance cap; LOD1-3 (`scripts/rigid_lods.sh`) from the installed LOD0 at 6 / 15 / 30 mm caps,
   texture guard off, quality floor 0.05. `MP_UV0_FREE=1` lets faces with a zero-area source UV triangle collapse (the
   solidified rims: without it every cape stopped at about 400 triangles at any cap). `scripts/rigid_pack.py` writes
   the four levels into the installed GLB (names, materials, variant mappings unchanged). The capes are regular
   25-column grids on smooth, nearly ruled surfaces, so the 2 mm cap keeps 35 % (top: the quiver press-in) and 20 %
   (low) of them.

## Gates (installed -> candidate; `review/gates/`)

- UV audit (`scripts/reduction_uv_audit.py`, a copy of the shared one that checks far levels with their own maps;
  the shared one raised KeyError on lod_repair far maps): LOD0 **0** escaping faces on the body and all three
  attachments; body LOD1 (Blender collapse, as built by the project) 80 vs the installed LOD1's 49; LOD2/3 0; capes and
  hood 0 at every level.
- Error over every clip: body p99 4.66 / max 16.4 mm (pass); capes and hood at rest: top 1.86 / 4.5 mm, low 0.42 /
  0.69 mm, hood 1.78 / 2.34 mm (clearances by construction: legs 6 mm inside the lower cape, hood 16 mm off the head).
- Largest posed/rest face area ratio of a new face 5.15 (source faces 6.66). Lowest point per clip at every LOD equal
  to the installed (`review/gates/lod_check.txt`); top LOD0/1 1.7999/1.7998 m (installed 1.7999/1.8001), LOD2/3 1.7962
  (installed 1.7996).
- Contact (`scripts/contact_gate.py`, 15 Hz, every clip; the installed body against the reduced faces on the same
  vertices): bow, arrow and hand points that turn from clear to more than 5 mm inside: Attack 1 bow point, AttackRanged
  1 arrow point, Death 4 bow / 3 hand points, Dead 16 hand points (sign noise next to the open hem, 0 mm clearance
  change); largest clearance loss of a point within 2 cm of the body 7.4 mm (bow, Attack), 4.2 mm (bow, Death), under
  4 mm elsewhere.
- Winding 0 inverted closed parts on all four exports; drop-in check (`scripts/dropin_check.py`): nodes, skin joints,
  LOD0 materials and images, variants, mesh names identical (body: 8 far-LOD images rebuilt by `repair.py`);
  `same_clips.py`: clips, skin, nodes identical.

## Review

Textured Blender renders (`scripts/review_render.py`, a copy of the archer's with close-up views; tier atlases from
`../xeen_archer_claude/textures/review_xarch_*.png`; `review/glb_after/` holds the candidate set), installed left,
reduced right, same view, read at full size:
- `review/sheet_body_a.png`, `sheet_body_b.png`, `sheet_body_c.png`: Standing, Walking 12, AttackRanged 30 (full
  draw), each front / 3/4 / back, every skin (B and C with hood and capes);
- `review/sheet_close_a.png`: face front / 3/4 / profile, both hands at rest and at full draw (bow grip, nock), boots,
  back with quiver at rest and at full draw;
- `review/sheet_close_b.png`: tier B hood 3/4, back (cape seam under the quiver), legs and lower cape, at rest and
  Running 8;
- `review/sheet_cape_b.png`: tier B Running 8 and Death 60 (cape swung out, corpse on the cape).

No visible difference found: face, hair, hands and bow grip identical; capes and hood keep their outline, hem and
press-in under the quiver. Not checked: in game, the LOD1-3 levels by eye (numbers only), motion at full speed.

## Replay (project folder)

```sh
G="../claude_shared/gltf_venv/bin/python -W ignore"
$G scripts/make_sets.py a
MP_DMAX=0.005 MP_DMAX_POSED=0.01 MP_GROUPS=1:0.7,2:0.7,3:0.6 SETS=a $G scripts/mpqem.py work/before/xeen_archer.glb Archer 0.6 p10
$G scripts/evaluate.py work/before/xeen_archer.glb Archer work/mp_p10_r60.npz
scripts/build_body.sh work/mp_p10_r60.npz export/xeen_archer_p10r60.glb
for p in capetop:CapeTop capelow:CapeLow hood:Hood; do s=${p%%:*}; n=${p##*:}; $G scripts/make_sets_rigid.py work/before/xeen_archer_$s.glb $s
  SETS=$s MP_RIGID=1 MP_UV0_FREE=1 MP_DMAX=0.002 $G scripts/mpqem.py work/before/xeen_archer_$s.glb $n 0.4,0.3,0.2 ${s}z; done
scripts/rigid_lods.sh capetop CapeTop 0.12 0.06 0.03; scripts/rigid_lods.sh capelow CapeLow 0.1 0.05 0.025; scripts/rigid_lods.sh hood Hood 0.25 0.125 0.06
$G scripts/rigid_pack.py work/before/xeen_archer_capetop.glb export/xeen_archer_capetop.glb work/mp_capetopz_r30.npz work/mp_capetop_l1_r12.npz work/mp_capetop_l2_r6.npz work/mp_capetop_l3_r3.npz
$G scripts/rigid_pack.py work/before/xeen_archer_capelow.glb export/xeen_archer_capelow.glb work/mp_capelowz_r20.npz work/mp_capelow_l1_r10.npz work/mp_capelow_l2_r5.npz work/mp_capelow_l3_r2.npz
$G scripts/rigid_pack.py work/before/xeen_archer_hood.glb export/xeen_archer_hood.glb work/mp_hoodz_r40.npz work/mp_hood_l1_r25.npz work/mp_hood_l2_r12.npz work/mp_hood_l3_r6.npz
# gates: reduction_uv_audit.py, evaluate.py, lod_check.py, contact_gate.py, dropin_check.py, same_clips.py, check_winding.py
# review: review/glb_after/ = candidate body as xeen_archer.glb + the three attachments + the installed bow and arrow;
scripts/render_batch.sh work/render_jobs_1.json; then the pair sheets (scripts/pair_sheet.py)
```

MeshLab's ladder in `repair.py` is not deterministic: a rerun of `build_body.sh` gives slightly different LOD2/3.

## Install (done 2026-12-01 on the orchestrator's go; `work/install.log`)

Installed under `bindings.lock` with `tools/install_model.py <export> --world xeen --name <stem>.glb` (it refuses a
source path as input; it writes `assets_source` itself): sources sha256 body 3ef381420303, capetop a3eb63043d4a,
capelow 5109075c8bfb, hood 8d6326621f6b. Winding 0 on all four; `build-xeen/game/openyamm --world xeen
--headless-validate-actor-models`: 342 descriptors on 95 models, 0 refused. Runtime counts in `assets_dev` (after the
cook's back-face split): body 9,745 / 5,079 / 2,688 / 1,450 (shadow LOD1-3 4,854 / 2,426 / 1,211), capetop 674 / 228 /
117 / 66, capelow 478 / 240 / 120 / 60, hood 780 / 403 / 204 / 113. `../xeen_archer_claude/README.md` carries the
post-install line.

Original install steps:

Under `flock output/xeen_locks/bindings.lock`: copy `export/xeen_archer_p10r60.glb` to
`assets_source/worlds/xeen/models/xeen_archer.glb` and the three attachment exports to their names (temp file +
rename), `check_winding.py`, then `tools/install_model.py <file> --world xeen` for the four files, the actor-model
validation (0 refused). Names, nodes, skins, clips, materials, variants and sockets are unchanged, so `actors.yml`
does not change. Rollback: the same with `work/before/xeen_archer{,_capetop,_capelow,_hood}.glb`.
