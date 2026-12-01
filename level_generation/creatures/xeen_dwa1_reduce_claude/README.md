# Xeen Mad Dwarf cloak reduction (`xeen_dwa1_cloaked`, 2026-12-01): installed 2026-12-01

Brief: [xeen_reduce_20261201/BRIEF.md](../xeen_reduce_20261201/BRIEF.md). Lease `xeenreduce:dwa1`. No Meshy, no
retexture, no credits. Used by Mad Dwarf A-D and the Clan King (skins `xdwa_a`..`xdwa_d`).

Source: the installed `assets_source/worlds/xeen/models/xeen_dwa1_cloaked.glb` (sha256 8e35657fdefd, identical to
`xeen_tiers_claude/remake_c/export/`), copied to `work/before/` with the `assets_dev` copy (`SHA256SUMS`): the rollback.

## What was cut

LOD0 was 8,785 body (the MM6 dwarf body, already reduced by `mm6_dwa1_reduce_claude`) + 5,572 cloak. The cloak is
`make_cape.grid_mesh(41, 34)`: a closed 6 mm shell (outer sheet, inner sheet, four edge strips) on 13 x 7 cloth bones.
Only the cloak was cut; the body primitives, skin, nodes, clips, materials, variants and images are byte-identical
(`scripts/same_check.py`: changed primitives = the cloak of LOD0, LOD1 and their shadow meshes only). The body was not
re-cut: it is already at its reduction stop and every gate of that project depends on it.

| | LOD0 | LOD1 | LOD2 | LOD3 | shadow 0-3 |
|---|---:|---:|---:|---:|---|
| installed source | 14,357 (cloak 5,572) | 6,388 (cloak 1,996) | 2,912 | 1,345 | same as colour |
| **candidate** `export/xeen_dwa1_cloaked.glb` (sha256 2b6e087a1c0d) | **11,081 (cloak 2,296), -22.8 %** | **5,856 (cloak 1,464)** | 2,912 | 1,345 | same as colour |

Installed runtime (backface copies of the double-sided body): 14,464 / 6,457 / 2,970 / 1,416 -> about
11,188 / 5,925 / 2,970 / 1,416.

## Route (`scripts/`)

- `cape_lib.py`: the cloak's layout, checked on the GLB's own arrays (`structure()`: grid UVs, inner twin = outer
  + 1394 at 6 mm with the same weights, inner faces = reversed outer faces, strip vertices = boundary points).
- `cape_mpqem.py`: the pose-aware half-edge collapse of the MM9 reductions (`mpqem.py`, Highwayman copy) on the outer
  sheet only, scored over every clip (10 Hz, Death 30 Hz; mean + 1.0 x max over poses, `MP_MAXW=1`; 0.1 let hinge
  rows go and cost 29 mm in Death), boundary points may slide along the boundary (corners fixed, boundary planes in
  every pose). Every output vertex is a source vertex. The inner sheet is re-emitted as the reversed twins of the kept
  outer faces and the strips are rebuilt between kept boundary points (`cape_lib.assemble`), so the shell stays
  closed. LOD1 is a further cut of the same collapse (nested).
- `swap_cape.py`: writes the candidate (cloak primitive of LOD0, LOD1 and their shadows replaced, compacted).
- Gates: `cape_eval.py` (surface deviation, the clearance test on the reduced surface), `cape_reveal.py` (body
  vertices the reduced cloak shows that the source hides), `gates.sh` (remake_c's cloth_clearance, seam_check,
  fine_floor on before and candidate), `same_check.py`, `lod_bounds.py`, `lod01_copy.py` (UV audit input),
  `pair_sheet.py` + `sheets.sh` (review sheets).

Ladder (cloak only, surface distance source -> reduced over every frame at 30 Hz, mm, worst clip):

| step | cloak | p99 living / Dead | max | |
|---|---:|---|---:|---|
| r50 | 2,840 | 1.5 / 2.7 | 12 | |
| **r40** | **2,296** | **2.0-2.5 / 5.0** | **14** | **picked: no visible change on any sheet** |
| r33 | 1,908 | 3.3 / 7.2 | 15 | |
| r25 | 1,464 | 5.7 / 10.7 | 20 | = the installed LOD1 grid cloak (5.7 / 10.3 / 23): picked for LOD1 |

Tried and dropped (not in the scripts): locking the hinge rows (stalls at 2,048, worse elsewhere), contact-weighted
quadrics, a body poke guard. The "teeth" first seen at the cloak's lower edge in a Fidget close-up came from the sheet's
`--focus` cut (it drops whole triangles, and the candidate's are larger); `--crop` renders the whole model and crops.
`cape_reveal.py` found no body vertex revealed there.

## Gates (installed -> candidate; `review/gates/`)

- Cloth clearance, deepest cloak point inside the body over every frame (`cape_eval_final.txt`): identical in every
  clip (Sprint 4.75 cm, Death 4.72, Dead 2.80, Attack 2.35, Running 2.44, Fidget 2.00, Run2 1.83 cm, both). remake_c's
  `cloth_clearance.py` (which reports the frame with most vertices): WORST 0.047 both, fewer vertices in every clip
  (`before_clearance.txt`, `cand_clearance.txt`).
- Floor (`fine_floor.py`, every clip at 240 Hz, per primitive): identical. Keys/seams (`seam_check.py`): identical.
  Floor audit inputs (body, clips) unchanged and the cloak's lowest point is unchanged (subset of the source vertices),
  so `floor_audit.py` is unchanged by construction.
- Arm/hand gate: body primitives, skin and clips byte-identical, so its result cannot change.
- Show-through (`cape_reveal.py`, every clip at 10 Hz, back/left/right/3-4/front; `reveal_r40.txt`,
  `reveal_lod1_r25.txt`): body vertices the source cloak hides and the candidate shows: at most 5 in any one view
  (sum 158 over 805 views), while 277 that the source shows are now hidden (the cloak rests within millimetres of the
  tunic, so single vertices flip both ways). LOD1: at most 8 (sum 608, newly hidden 1,144). No visible change on the
  sheets.
- UV audit (`uv_audit.json`, LOD0/LOD1 copy): 0 escaping LOD0 faces (body and cloak); LOD1 cloak 0, LOD1 body 199 = the
  source's own 199. Winding: 0 inverted closed parts. Variants: unchanged on every changed primitive.
- LOD heights (`lod_bounds.py`): LOD0/LOD1 1.4009 m both; LOD1 bounds shortfall 4.2 -> 0.3 mm. **Pre-existing, not
  changed here:** LOD2/LOD3 are 7.3/8.2 cm lower than LOD0 in the installed model and in `mm6_dwa1.glb` itself (the
  helmet spike was lost by the 2026-10-22 LOD repair, `lod_repair_claude`); picking bounds use the coarsest LOD.

## Sheets (`review/`)

`sheet_cape_close_xdwa_c.png` (Standing, Attack wind-up, Fidget, Run2; back/left/3-4), `sheet_body_xdwa_{a,b,c,d}.png`
(Standing, Walk2, Sprint; front/3-4/back, every skin), `sheet_death_xdwa_a.png` (Death, Dead, with top views),
`sheet_lod1_xdwa_a.png`, `sheet_face_xdwa_a.png` (face unchanged: body bytes identical).

## Replay

```sh
MP_MAXW=1 python3 scripts/cape_mpqem.py work/before/xeen_dwa1_cloaked.glb work/mp/final.npz 0.4,0.25 --death-hz 30
python3 scripts/swap_cape.py work/before/xeen_dwa1_cloaked.glb work/mp/final.npz export/xeen_dwa1_cloaked.glb --lod0 r40 --lod1 r25
scripts/gates.sh cand export/xeen_dwa1_cloaked.glb assets_source/worlds/mm6/models/mm6_dwa1_axe.glb@Axe   # absolute paths
python3 scripts/cape_eval.py work/before/xeen_dwa1_cloaked.glb work/mp/final.npz r40 r25 --installed-lod 1
python3 scripts/cape_reveal.py work/before/xeen_dwa1_cloaked.glb work/mp/final.npz r40 all --dirs back,left,right,three,front
scripts/sheets.sh
```
The collapse is deterministic (a rerun reproduced `final.npz` exactly).

## Install (on the orchestrator's go only)

Under `flock output/xeen_locks/bindings.lock`: copy `export/xeen_dwa1_cloaked.glb` to
`assets_source/worlds/xeen/models/xeen_dwa1_cloaked.glb` (temp file + rename), `check_winding.py`, then
`tools/install_model.py <that source> --world xeen`, the actor-model check (0 refused). Names, nodes, skins, clips,
materials and sockets are unchanged, so `actors.yml` does not change. Rollback: install `work/before/xeen_dwa1_cloaked.glb`.
A rebuild from `remake_c` (`build_cloth.sh`) must re-run this reduction.

## Installed 2026-12-01

On the orchestrator's go, under `output/xeen_locks/bindings.lock`: winding 0, `tools/install_model.py
export/xeen_dwa1_cloaked.glb --world xeen --name xeen_dwa1_cloaked.glb`; `assets_source` matches the export (cmp).
Actor-model check (`build-xeen/game/openyamm --world xeen --headless-validate-actor-models`): 342 descriptors on 95
models, 0 refused (`review/gates/actor_models_after_install.log`). Runtime `assets_dev` counts: 11,188 / 5,925 / 2,970 /
1,416 (was 14,464 / 6,457 / 2,970 / 1,416). Lease released.
