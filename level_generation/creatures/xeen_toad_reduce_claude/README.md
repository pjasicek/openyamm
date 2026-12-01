# Xeen Giant Toad (`xeen_toad.glb`) triangle reduction: e25 installed (2026-12-01)

Brief: [xeen_reduce_20261201/BRIEF.md](../xeen_reduce_20261201/BRIEF.md) (no-retexture branch; tongue and mouth exact).
Lease `xeenreduce:toad` (owner `xeen-reduce-witch-toad-20261201`, released at the end); the creature's own lease was free.
`../xeen_tiers_claude/remake_b/` was only read; `../xeen_toad_claude/README.md` got the post-install line. No Meshy, no credits.
**Installed 2026-12-01** on the orchestrator's go (no visible change on `sheet_first_look.jpg`, `sheet_xstk_c.jpg`), under
`output/xeen_locks/bindings.lock`: source matched the rollback copy (`e37bfb88…`) before; winding 0;
`tools/install_model.py export/xeen_toad.glb --world xeen --name xeen_toad.glb` (source now `38be8717…`, cooked runtime);
`build-xeen/game/openyamm --world xeen --headless-validate-actor-models`: 342 descriptors on 95 models, 0 refused
(`review/gates/actor_models_after_install.txt`). Installed counts in `assets_dev`: LOD0 7,854 + Tongue 478 = 8,332
(was 10,032), LOD1-3 3,952 / 2,476 / 1,291 (was 4,799 / 2,434 / 1,272), shadow 7,795 / 3,897 / 2,414 / 1,202.

## Source

- Installed `assets_source/worlds/xeen/models/xeen_toad.glb` (sha256 `e37bfb88…`) = the project's final export
  (`../xeen_toad_claude/export/xeen_toad_final.glb`, `0fb89757…`) plus the remake_b skins `xstk_b`, `xstk_c`: LOD0 primitives,
  Tongue, skin and all eight clips byte-identical (`scripts/geo_same.py`). All five skins share one mask image.
- Rollback copies in `work/before/`: installed source `xeen_toad.glb`, `xeen_toad_assets_dev.glb`, `xeen_toad_project_export.glb`.

## Result (`export/xeen_toad.glb`, sha256 `38be8717a0f1…`)

| | LOD0 body | + Tongue | runtime LOD0 (back-face split) + Tongue | LOD1 | LOD2 | LOD3 | shadow 0-3 |
|---|---:|---:|---:|---:|---:|---:|---|
| installed | 9,491 (Toad_A 9,412 + Mouth 79) | 478 | 9,554 + 478 = **10,032** | 4,744 | 2,369 | 1,182 | 9,491 / 4,744 / 2,369 / 1,182 |
| **e25** | 7,795 (Toad_A 7,716 + Mouth 79) | 478 | 7,854 + 478 = **8,332 (-16.9 %)** | 3,897 | 2,414 | 1,202 | 7,795 / 3,897 / 2,414 / 1,202 |

Every LOD0 vertex is an installed vertex (positions, normals, UVs, joints, weights are the installed bytes; only index
buffers changed). The Mouth primitive and the Tongue node are untouched; clips, skin, nodes and every non-far material
with its images resolve identically (`scripts/same_base.py`). The four remake_b far-variant copies
(`Toad_A_LOD2_xstk_b` ...) are replaced by repair.py's own (`Toad_A_xstk_b_LOD2` ...) and dropped (`prune_materials.py`);
the file is 13.4 -> 13.1 MB.

## Route

`scripts/mpqem.py` (pose-aware half-edge collapse from `mm9_annud_reduce_claude`, Xeen main: node, kept primitives, texture
guard over all five baked skins from `skin_textures.py`, `MP_AUDIT=1` chart test, `MP_W5=4`), with the distance guard
(`MP_DMAX_MM=2.5` at every 10 Hz pose of every clip, `MP_DSTEP=1`): no dropped vertex leaves the new surface by more than
2.5 mm in any pose. Every group is asked for 0.5; the guard stops it.

Kept exactly (`scripts/make_sets_toad.py c`, 2,504 of 9,412 Toad_A faces plus the Mouth primitive):
eye domes, brow gland, upper-arm lobes (pieces of up to 80 faces); lips (every face with a Jaw weight and faces within
2.5 cm of a Mouth vertex); snout in front of z 0.74 above the lip line (nostrils); lids and brows (body faces within 3 cm of
an eye dome or the gland) and the mirrored right dorsolateral ridge (part of the body shell); soles; one error-lock round
(faces within 1.5 cm of the 12 vertices over 5 mm in ladder c3; a single back vertex reached 14 mm in Running).
Groups: body, foreleg arms, forefeet, hind legs, hind toes, head rest, throat.

## Ladders (limits for the 0.85 m GLB height: p99 <= 2.55 mm, max <= 12.75 mm, IoU >= .98, SSIM >= .93)

| ladder | sets / guard | body LOD0 | runtime + tongue | p99 / max mm (worst) | IoU / SSIM | result |
|---|---|---:|---:|---|---|---|
| a | a, DMAX 2 / 3 / 5 (every 4th pose) | 7,761 / 7,109 / 6,579 | 8,297 / 7,643 / 7,111 | 1.83 / 14.2, 2.85 / 14.2, 4.40 / 12.5 | .997-.994 | fail (max: one back vertex, Running) |
| c | a, DMAX 2 / 3 / 4 every pose | 7,829 / 7,175 / 6,785 | 8,366 / 7,710 / 7,317 | (err_np: same 14.3 mm vertex) | | not laddered |
| d | b (error lock), DMAX 2 / 2.5 / 3 | 7,909 / 7,601 / 7,269 | 8,446 / 8,138 / 7,804 | 1.75 / 6.9, 2.25 / 4.9, 2.72 / 6.9 | .997 / .997 | pass / pass / fail |
| **e** | **c (+ lids, brows, ridge), DMAX 2.5** / 3 | **7,795** / 7,475 | **8,332** / 8,007 | **2.22 / 4.93 (Fidget:6)**, 2.70 / 6.9 | **.996 / .997** | **PASS, picked** / fail |

d25 was built first (`work/cand_d25.glb`, 8,138); its face close-up showed small changes around the eyelids, so the lids,
brows and the ridge were added (e).

## Gates, installed -> e25 (`review/gates/`)

- UV chart audit LOD0: 0 escaping faces (Toad_A, Mouth, Tongue); LOD1 115 (installed LOD1 109; Blender collapse as the
  project builds it); far levels have their own maps. No LOD0 escapes, so no close-ups to read.
- `texture_quality.py`: Toad_A identical (atlas 71.9 %, spread 1.49, stretch p90 1.19 -> 1.20).
- Winding: 0 inverted closed parts.
- Clip gates (the D-118 gates on the GLB, `scripts/clip_gates_glb.py`, every key): floor equal or higher in every clip;
  hind-leg edge stretch max 5.82 cm both (Death; Attack 2.08 -> 2.95, Hit 2.04 -> 2.70, Walking 4.14 -> 4.40, gate 6);
  face area ratio and the thigh-over-back measure unchanged.
- Ladder error over every 3rd frame of every clip: p99 2.22 mm, max 4.93 mm; per group (`err_np.py`) max <= 4.93 mm.
- LODs (`lod_check.py`, every frame, every LOD): heights 0.849 / 0.849 / 0.8477 / 0.8477 m (installed 0.849 / 0.8481 /
  0.8477 / 0.8298); lowest point -0.67 / -0.61 / -0.65 / -0.65 cm (installed -0.67 / -0.64 / -0.65 / -0.22); 0 stretched faces.
- Far ladder (`lod_repair_claude/scripts/repair.py`, run in `lodrep/`, spec 0.31/0.155 = the installed far counts):
  LOD1 0.6 / 5.8, LOD2 2.5 / 8.3, LOD3 5.1 / 8.0 (installed 0.4 / 5.5, 3.0 / 8.3, 5.8 / 8.4); `verify_far_only` OK.
  (The default r25_12 step passed too but with LOD3 945 and outline 8.4.)
- Variants on every LOD and shadow LOD: Toad_A primitives carry all 5 skins at L0-L3 and S0-S3, as installed.
- Shadow (scale 120): LOD3 shadow over 1 unit outside LOD0 3.3 % (installed 3.5 %).
- Not run: in game, the floor_audit tool (it reads the installed binding; LOD0 floor compared above), the viewer.

## Sheets (`review/`)

`sheet_first_look.jpg` (every skin: 3/4, face, open mouth with the tongue, forefoot; installed | reduced), then
`sheet_<skin>.jpg` for toad_a/b/c and xstk_b/c (front, 3/4, back, side in Standing; Walking, Running, Attack with the tongue,
Dead; face, mouth, forefoot, hindfoot close-ups; installed | reduced | 4x difference). Renders are Blender Workbench with
each skin baked from the base colour, mask and ramps (`skin_textures.py`), `scripts/render_pair.py`.

## Install (done 2026-12-01, under `flock output/xeen_locks/bindings.lock`)

1. Winding (`level_generation/decorations/mm8_3d/animated/scripts/check_winding.py`, 0), then `tools/install_model.py export/xeen_toad.glb --world xeen --name xeen_toad.glb`.
2. Actor-model check as remake_b's `locked_apply.sh` (`--headless-validate-actor-models`, 0 refused). Nodes, skins, clips,
   materials and sockets keep their names, so `actors.yml` does not change.
3. Line in `../xeen_toad_claude/README.md`: "LOD0 reduced post-install on 2026-12-01 by `xeen_toad_reduce_claude`; a
   rebuild from this project must re-run that reduction."
Rollback: `tools/install_model.py work/before/xeen_toad.glb --world xeen --name xeen_toad.glb`.

## Replay (project folder)

```sh
B="blender --background --factory-startup --threads 4"; G=../claude_shared/gltf_venv/bin/python
REA_GLB=$PWD/work/before/xeen_toad.glb REA_NODE=Toad $B -P scripts/import_source.py; REA_PROTECT=Head,Jaw $B -P scripts/dump_mesh.py
$G scripts/analyze.py work/before/xeen_toad.glb Toad; $G scripts/skin_textures.py work/before/xeen_toad.glb Toad work
$G scripts/make_sets_toad.py a                       # then mpqem c3 (DMAX 3, every pose) -> err_np ERR_DUMP -> errlock.py -> sets b
EYELID=0.03 EXTRA_SETS=work/glb_sets_b.npz $G scripts/make_sets_toad.py c
scripts/run_e.sh                                     # mpqem DMAX 2.5 / 3 -> runtime counts -> err_np -> reduce_ladder -> compare
scripts/build_mp.sh mp_e25_r50                       # swap -> LOD1 -> shadow tuck -> variants -> far ladder -> prune -> winding
scripts/gates.sh mp_e25_r50; scripts/shots.sh export/xeen_toad.glb review/pairs/red   # + pair_sheets.py
```
