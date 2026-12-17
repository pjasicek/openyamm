# rob_corrupted_elf_claude: Rise of Baa Corrupted Elf (tiers A, B, C) on the MM7 elf archer base (mm7_m154)

## Elf head installation on 2026-12-12

Installed 0d38999c over 6c7ed958. Repaired the eyes, mouths and hairline using the three approved face paints on the fitted heads.
Rebuild from the installed baseline with work/headfix/hf_build.sh hf9, using the _uv output. The original viewer copies stay frozen in work/headfix/installed. Tier A needs the head quadrant of its combined hair and head layout. Fixes include softening the cap edge and removing the loose strand. Hair edges are still sharp at the temples. Two independent builds produced ffd7e347 before the LOD1 refit. The refit preserved all 1,440 animation channels and 40 images and cleared 406 chart flags. Shared failure keys compared with inst are unchanged for all tiers. The prior grip and motion exceptions remain. See review/headfix/hf9_head_a.png through hf9_head_c.png.
Winding clean on both copies. Desktop and Android textures checked. Actor validation refused no models.
The viewer switched 24 times with no failures. Composite viewer passed. Logs in
rob_recruit_claude/work/install_batch.pQanspp8/.

Earlier build notes below describe their individual revisions.

## Head fix 2026-12-12 (lane rob_fix_elfhead): STOPPED for the release, nothing installed

The installed copy is unchanged. The head work lives in `work/headfix/`: hf6 was rejected, and hf7
(`work/headfix/out/hf7.glb`, built by `work/headfix/hf_build.sh hf7`) is half done. Tier A's LOD1 face is broken, and
the gates and sheets have not run on it. 30 of 40 Meshy credits are spent. Status and next steps:
`../rise_of_baa/handoff_20261212/ELF.md`.

## Handoff 2026-12-11 (rob_L7b, evening): INSTALLED

**Installed 2026-12-11** on the orchestrator's word (`work/install/install.sh`, log `work/install/install.log`):
`assets_source/engine/models/rob_corrupted_elf.glb` = `export/rob_corrupted_elf.glb` = `work/heads/capped_a6.glb`
(sha256 6c7ed9585c2bb80c2fdad9affdb48c8b63612d927ae1d13daf7bcd33bf7be025), cooked into `assets_dev` (63a7f8ab…)
with the normal-map sidecar `rob_corrupted_elf.cook.yml`; winding 0 inverted on both copies; all-worlds actor
validation 1378 descriptors on 416 models, 0 refused; review viewer rebuilt from the engine copy (check_viewer 24
switched, 0 failed); composite row `work/row.json` published, check_composite exit 0; binding block "L7
corrupted_elf" in `../rise_of_baa/bindings_draft.yml` (Archer A's binding, scale 124.9 = 103 x 188 / 155, the MM7
Archer's bow and arrow). Lease released. Nothing is running. Paths are relative to
`P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_elf_claude`. No Meshy this session.

### Meshy jobs (35 credits, primary account, all SUCCEEDED; recorded in creature_3d_progress.json)
| Job | Kind | Task id | Credits |
|---|---|---|---|
| retexture_body_a_v1 | retexture meshy-7, 4K | 01a2647a-b8d4-71f1-af1c-d3aabb1bb552 | 10 |
| retexture_body_b_v1 | retexture meshy-7, 4K | 01a2647a-cf8e-72a6-9c9b-21ee7abfe188 | 10 |
| retexture_body_c_v1 | retexture meshy-7, 4K | 01a2647a-e9d0-7657-a94b-9849a1b7055d | 10 |
| hair_cap_st_v1 | Smart Topology of the A hair cap (from master 00) | 01a265e7-fbf9-76de-8dcd-b14aac656fb1 | 5 |

### Last good files (sha256, first 16 hex)
| File | sha256 | What |
|---|---|---|
| export/rob_corrupted_elf.glb = work/heads/capped_a6.glb | 6c7ed9585c2bb80c | **installed** (= assets_source/engine/models/rob_corrupted_elf.glb) |
| work/heads/capped_a2.glb | 85e182c65b1a1b60 | the candidate before the tier A eye/crown fix |
| work/heads/capped_a1.glb | de951a35… | same, C neck fix v10 (glb_diff a1/a2: only images differ) |
| work/export_p1.glb | ad6978a78d209139 | the export before hoods/cap; gates in review/gates/final_p1/ |
| work/heads/shells/hood_b_z5u.npz / hood_c_z5u.npz / cloak_c_z5u.npz | 4bf0863d05b17faa / 9977b43d42258fe0 / 934ce147856ad172 | shells: v5u UVs (4 LSCM charts, sparrow) + z5 skin |
| work/heads/paint/hood_b_v15.png / hood_c_v15.png / cloak_c_v10.png | c9b9016b5e4fba0e / dcd26c0719183ae0 / 4bbbd73f179fcbc1 | shell paint (crown 0.6,0.85,0.35; cloak soften 0.5) |
| work/heads/paint/body_c_head_v11.png | e06346d7d37830d2 | C head, neck fleck fixed (fleck_fix.py --db 3) |
| work/heads/hair/hair_a_v2rs.npz | 5b2f915d354e7e11 | A cap: repacked (repack_cap.py) + ear flaps slimmed (shrink_ears.py) |
| work/heads/hair/hair_a_a2.png / paint/body_a_head_a2.png | c5896d244076d20c / 42391084aabaa875 | A cap and head paint from L1's cleared masters |
| base/mm7_m154.glb | 4653dd76b8827204 | installed base (unchanged) |

### How it was built
- Shells: `hood_shell.py --head-band 0.03 --twist-max 0.5 --shoulder-zone 0.12,0.16,1.32,1.38` (sweep
  work/heads/shells/sweep.sh; z5 won: Hit body pokes 17, head 0 on pen_check.py), then `reskin.py` onto the v5u UVs.
- Paint: `work/heads/paint_crown.sh` (shell_paint.py with per-kind raster charts, lining from nearest outer texel in
  3D, `--crown`), `bake_bc.sh`; A: `work/heads/hair/paint_a.sh $P/references_hd/heads/masters/a/cap a2` (also bakes
  B/C, attaches every part, builds the viewer), `render_a.sh` → work/heads/hair/a_a1_vs_masters.png.
- Masters a/cap hashes recorded in creature_3d_progress.json (references_hd.paint_masters.a_cap).

### Gates on the candidate (review/gates/final/, work/tiergates/a1_*, work/final_a1.log)
- winding 0 inverted; check_viewer 24 switched, 0 failed; reduction_uv: LOD0 0 escaping everywhere; far LODs as p1.
- texture_quality: Elf_hood_b 75.5 % / p90 1.29 / frag 0 %; Elf_hood_c 73.0 / 1.29 / 0; Elf_cloak_c 73.8 / 1.05 / 0;
  Elf_hair_a 69.2 / 1.07 / 1.9. **M154_A body 62.2 %** (p1 70.5 %): cut_helmet.py removed the helmet's UV area;
  open for the orchestrator (repack the body or accept).
- Per-tier shared gates vs base (work/tiergates/run.sh, worst.py), new FAIL rows: A 9 (hair ends at the shoulders,
  LOD2 30-47 mm, hidden), B 5 (head pen Hit 11-12 mm, was 18 rows up to 33 mm; bow shadow LODs), C 13 (head pen
  Hit/Death 11-12 mm, was 18 rows; C shadow LODs: the outer cloak shell is an open surface, arm/bow under it count).
- Arm and hand per tier (work/tiergates/arm_a1.log): A as p1; B/C Attack/Death/Walking hand rows up to 6 cm are the
  hands passing under the capelet or cloak, no poke-through in review/fin_arm_gate.png.
- Grip: GRIPAUDIT PASS (rise_of_baa/grip_audit/runs/elf.txt); sheet review/grip/grip_fin_a.png (Death 1.458 s back
  excess 28 mm, 7 points at the fist's rim beside the thumb; the hand closes on the grip in every view).
- lod_check (>40 share LOD1/2/3): A 2.91/1.14/2.90 %, B 5.75/8.93/11.04 % (p1 5.90/9.57/11.68), C 1.38/0.83/1.19 %.

### Sheets for the orchestrator
review/vs_maestro_{a,b,c}.png, review/fin_a_head.png (A head six views incl. Hit), review/fin_hit_{b,c}.png (Hit
0.208 s), review/fin_hood_{b,c}.png, review/fin_draw_{b,c}.png, review/fin_arm_gate.png, review/grip/grip_fin_a.png,
work/heads/hair/a_a1_vs_masters.png, work/heads/paint/neck_v15_v16.png, review/shots_sheet_{a,b,c}.png.

### Tier A eyes and crown (orchestrator review of capped_a2), attempt a5: partial, stopped before install
- Causes found:
  - The skin is closed over the eyes and carries the painted eyes. The two eyeball parts behind it (48 tris each)
    poke 2.6-3.9 mm through the lower lids (work/heads/hair/eye_holes.py, front_rays.py): the pale patch with the
    jagged edge. While painting they also hid the skin under the eyes from the masters, so --fill3d put lid/lash
    colours there (dark smear, white dotted blob).
  - The cap's smooth normals average both sides of folds (corners up to 178 deg off their face): black slits.
- Done (work/heads/hair/fix_a.sh, repaint_head_a.sh; capped_a5.glb f90d16fba0785755, not the export):
  scripts/push_eyes.py (eyeballs 8 mm back, every LOD); head repainted with the eyes pushed (body_a_head_a5);
  scripts/blob_fill.py (the dotted blob); scripts/scalp_hair.py (scalp under the cap painted as hair);
  scripts/fix_folds.py (60 deg crease normals: corners > 60 deg off their face 456 -> 0).
- Result (review/shots/a5_a_*.png, review/eyes_a2_a5.png, review/a5_front_zoom.png): the pale patches, the
  doubled look and the white blob are gone; the crown/parting slits are gone and Hit reads clean. **Still there:**
  a dark, thick lower lid line under both eyes (the paint there is light, so it is probably the base mesh's
  lower-lid crease shading where the masters' eyes sit lower than the base's sockets), and one dark wedge at the
  figure's left braid end in the front view (not the scalp; likely a shadowed cavity under the braid flap).
- Next ideas, not tried: smooth the skin normals around the eyes; pull the braid band's end onto the cap, or
  move the painted eyes onto the base's sockets.

### Tier A last try (a6, orchestrator: one last try at 0 credits, then install)
- Diagnosis: with the body's base colour flat (work/heads/hair/flat_skin.py) and then also a neutral normal map
  (flat_normal.py) the dark line under the eyes stays (review/shots/flat_a_front.png, flatn_a_front.png): it is the
  base mesh's lid crease, not paint.
- Kept: scripts/smooth_eye_normals.py (eye-ring normals blended to the broad face normal, all tiers; the line is
  thinner on A, and B/C lose their old under-eye patches: work/heads/hair/eyes_a5_a6.png, c_eyes_before_after.png).
- Not kept: scripts/braid_down.py (braid end pulled onto the cap, up to 8.6 mm: the wedge did not change,
  work/heads/hair/wedge_a5_a6b.png) and scripts/fill_hollow.py (moved nothing: the wedge is not a concave hollow
  of the cap there). The wedge at the figure's left braid end stays (front view only).

### Still open
- Body atlas 62.2 %: accepted by the orchestrator (no repack).
- Known, minor: small dark gap at B's hood side; B's crown is plain red without spirals; the lining is mostly filled
  (no master sees it); C cloak still shows broad fold bands; the A cap's stringy strips near the collar (accepted).
- Accepted by the orchestrator: the remaining eye line, the braid wedge, the minor items above.

### Decisions so far
- Hoods and the C cloak are own shells (hood_shell.py, 0 credits), with masters projected onto them; the cloak's fold
  contrast is softened 0.5 (approved).
- A keeps its hair as a separate Smart Topology cap; the two front locks are separate strips, as agreed. The old
  hair shell is hidden on A only.
- B/C paint v9: the front master is preferred up to 70 degrees and blended into the side masters by 81 degrees
  (proj_views.PREFER_BAND).
- The base mesh, skin and clips are unchanged. mm6_kni was never touched.
