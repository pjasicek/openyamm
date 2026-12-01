# Xeen Beholder Bat (`xeen_beholderbat.glb`) triangle reduction: d80, installed 2026-12-01

Brief: [xeen_reduce_20261201/BRIEF.md](../xeen_reduce_20261201/BRIEF.md) (no-retexture branch, geometry only). Lease
`xeenreduce:beholderbat`; the creature project's lease (`xeen_beholderbat`) was free. No Meshy, no credits. **Installed 2026-12-01** on the orchestrator's go (`tools/install_model.py export/xeen_beholderbat.glb
--world xeen --name xeen_beholderbat.glb` under `output/xeen_locks/bindings.lock`; assets_source = export, sha256 54dbbf38;
`--headless-validate-actor-models`: 342 descriptors on 95 models, 0 refused, `review/validate_actor_models.log`; runtime
in assets_dev 6,514 / 3,256 / 1,628 / 815). Lease released.

Source: the installed `assets_source/worlds/xeen/models/xeen_beholderbat.glb` (sha256 be59e9a1, identical to
`../xeen_beholderbat_claude/export/xeen_beholderbat.glb`); rollback copies in `work/before/` (`SHA256SUMS`).

| | LOD0 | LOD1 | LOD2 | LOD3 | shadow 0-3 |
|---|---:|---:|---:|---:|---|
| installed, runtime | 12,594 | 6,296 | 3,142 | 1,579 | 12,592 / 6,296 / 3,142 / 1,574 |
| **d80, runtime** (`export/xeen_beholderbat.glb`, sha256 54dbbf38) | **6,514 (-48 %)** | 3,256 | 1,628 | 815 | 6,512 / 3,256 / 1,628 / 810 |

Every LOD0 vertex is an installed vertex (positions, normals, UVs, joints, weights are the installed bytes; only the index buffer
changed). Clips, skin, nodes and sockets (`Socket_Pupil`, `Socket_TopEye`), material, variant `xbb_a`, ramps and LOD0 images are
unchanged (`verify_far_only.py`: only the far levels differ from the LOD1 build).

## Where the faces were (`scripts/probe_parts.py`, `scripts/sets_bbat.py`)

The hand build's parts are separate pieces: cap 3,248 (outer dome, rolled rim, and a 1,552-face inner shell hidden behind the
eye), eye 2,976 (UV sphere 48x32), membranes 2 x 912, small eye 720, lids 640, curls 2 x 296, knuckle balls 12 x 120,
bone tubes 12 x 96. Kept exactly (9.3 %): the pupil, iris and limbal ring (eye faces within 36 deg of the pupil axis; the ring
ends at 32 deg), the small eye's front (iris and highlight, 75 deg) and the lids.

## Route

`scripts/mpqem.py` (the Imp's pose-aware half-edge collapse, `mm9_imp_reduce_claude/`: every collapse scored over every clip,
texture guard, chart guard, seam slides) with group ratios scaled by the step (`MP_MULT`) and three additions:
- `MP_CAP`: a rest-pose distance cap per group (the tyrant `qem.py`'s guard: u and every vertex already collapsed into the fans
  stay within the cap of the new fan): cap 1.5 mm, eye 2, inner shell 3, small eye 1.5, balls 1.5, tubes 2, membranes 3, curls 2.
- `MP_QMIN`: the bone tubes (straight 10-sided tapers, rigid per bone) may collapse lengthwise into long faces (quality 0.02);
  with the default 0.2 the cut took sides off the tubes instead.
- `MP_SPHERE`: the eye turns inside the cap, so no new cap face may come within 190.3 mm of the eye centre (eye radius 190;
  installed clearance 190.5, d80 190.32, `scripts/eye_clear.py`). Without it the c80 inner shell reached 189.4.

Base ratios (x step 0.8): cap outer 0.75, eye sclera 0.5, cap inner 0.3, small-eye back 0.35, balls 0.6, tubes 0.45,
membranes 0.75, curls 0.75. Then `scripts/build_cand.sh`: `swap_mp.py` -> `build_lods.py` (`tools/build_actor_lods.py` LOD1 as
the project built it, extremes and corpse contact protected, snapped: 56 of 56) -> `carry_variants.py` ->
`strip_lod_materials.py` -> `lodrepair/scripts/repair.py` (project copy; **r25_12 accepted**: LOD1 0.4/5.4, LOD2 1.3/6.2,
LOD3 2.4/5.3; gates 6/16, 13/19.5) -> `verify_far_only.py` OK -> winding 0.

## Ladder (`work/selection_d.json`, `review/ladder_sheet_d.png`)

Thresholds scaled to the 1.88 m wingspan, as the MM7 Bat (`mm7_m158_reduce_claude`) and m552 did (p99 5.64, max 28.2 mm);
by height (0.553 m: p99 1.66, max 8.3) only d100 passes p99.

| Step | LOD0 | p99 / max mm (worst) | IoU / SSIM |
|---|---:|---|---|
| d100 | 7,618 | 1.62 / 4.55 (Death:24) | 0.998 / 0.998 |
| d90 | 7,028 | 1.82 / 5.36 (Death:21) | 0.998 / 0.998 |
| **d80** | **6,512** | 1.98 / 5.94 (Death:9) | 0.998 / 0.998 |

Exact per-group error of d100 (`scripts/err_probe.py`, all clips): all groups max 2.6 mm except the curls (4.55 mm in Death,
where the Body/UpperArm blend bends them). d90 and d80 renders are identical to the installed model at sheet scale.

## Gates (installed -> d80)

- UV charts (`claude_shared/reduction_uv_audit.py` on the LOD0 swap): **0** LOD0 escapes (source 0); `uv_escape.py` on the export
  0. LOD1 (Blender collapse, as built): 111 vs the installed LOD1's 43, colour error max 4.8 of 255 (gutter-filled, invisible).
  Full export with the fixed audit (`review/uv_audit.json`): LOD0 0, LOD1 111, LOD2 0 and LOD3 0 (own maps).
- Clip gates (`../xeen_beholderbat_claude/scripts/clip_gates.py`, scale 100): steps, accelerations and seams equal to 0.01 cm;
  lowest points equal or up to 0.1 unit higher (`review/clip_gates_{before,after}.txt`).
- Floor audit (`scripts/floor_check.py`): flier, standing 0.0..7.28, walking 1.25..7.98, living 0.0, corpse 0.0, **no problems**.
- LODs (`scripts/lod_check.py`, every frame of every clip): 0 stretched faces at any LOD (as installed); top 0.5524 / 0.5524 /
  0.5521 / 0.5521 m (installed 0.5529 at every LOD); span 1.882 m; min z -4.6 mm at every LOD (installed LOD0 the same).
- Winding 0 inverted closed parts. Texture quality LOD0: atlas 80.1 -> 79.8 %, spread 2.07 -> 2.09, stretch p90 1.13 -> 1.18,
  fragments 0.3 % (unchanged).
- Eye clearance 190.5 -> 190.32 mm (eye radius 190): the turning eye cannot poke through the cap.

## Review (look at these first)

- `review/sheet_body.jpg`: installed | reduced, textured and clay: front, 3/4, back, top, below (Standing), Walking, Attack
  (impact), AttackRanged, Dead.
- `review/sheet_closeups.jpg`: eye front, 3/4, side, low (iris, pupil, veins, cap rim), the small top eye and lids, cap back,
  both wings from above and below.
- `review/sheet_d_eye.jpg`, `review/sheet_d_clay.jpg`, `review/sheet_d_cap.jpg`: installed against d100/d90/d80.
Blender renders of the GLBs (EEVEE; the one tier baked with its ramps by `scripts/viewer_tiers.py`). No visible change found.

## Install (on the orchestrator's go)

Under `flock output/xeen_locks/bindings.lock`: copy `export/xeen_beholderbat.glb` to
`assets_source/worlds/xeen/models/xeen_beholderbat.glb` (temp file + rename), `check_winding.py`, `tools/install_model.py
assets_source/... --world xeen` (or the export, as the creature README does), `--headless-validate-actor-models` (0 refused),
and add the reduction line to `../xeen_beholderbat_claude/README.md`. Rollback: `work/before/xeen_beholderbat.glb`.

## Replay

```sh
B="output/xeen_model_remake/heavyslot.sh 8 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1"
REA_GLB=level_generation/creatures/xeen_beholderbat_reduce_claude/work/before/xeen_beholderbat.glb REA_NODE=Bat $B -P scripts/import_source.py
$B -P scripts/dump_mesh.py; scripts/tex_extract.py; scripts/sets_bbat.py a
SETS=a MP_MULT=1 MP_QMIN=5:0.02 MP_GROUPS=0:0.75,1:0.5,2:0.3,3:0.35,4:0.6,5:0.45,6:0.75,7:0.75 \
  MP_CAP=0:0.0015,1:0.002,2:0.003,3:0.0015,4:0.0015,5:0.002,6:0.003,7:0.002 MP_SPHERE=0,0.19,0,0.1903 MP_SPHERE_GROUPS=0,2 \
  REA_HEIGHT_M=1.88 scripts/run_mp.sh d 1.0,0.9,0.8
scripts/build_cand.sh mp_d_r80 && cp export/xeen_beholderbat_mp_d_r80.glb export/xeen_beholderbat.glb
```
Gates: `clip_gates.py`, `floor_check.py`, `eye_clear.py`, `lod_check.py` (REA_NODE=Bat), `reduction_uv_audit.py`,
`texture_quality.py`, `cook_count.sh`; review: `viewer_tiers.py`, `glb_close.py`, `pair_sheet.py`.
