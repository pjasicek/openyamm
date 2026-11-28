# hh_gloamer_claude: Gloamers A/B/C (Hesper map 1, lane K7b, Creepmire / D07 Ossuary)

**Stand-in (DECISIONS H-47):** the old `../hes_gloamer_codex/` body (9,070 triangles, 57-bone rig, nine clips, elder
throat sac) re-UVed and repainted by the H-4 route; `hes_gloamer_codex/` stays untouched (its export is copied to
`source/`). New look: tar-slick near-black skin, pale bone, faint sickly-green pores (D07: native tar-dweller, not
Kreegan, fire hurts it). Descriptors `HH Gloamer A/B/C` (monsters.yml family `gloamers`, block 10130, added by K10
while this ran: Gloamer L55, Tar Gloamer L65, Gloamer Brood-Host L75; my draft `proposal_monsters.yml` was dropped).

Lease: `python3 tools/creature_workspace.py claim --project level_generation/creatures/hh_gloamer_claude --identity
hesper:hh_gloamer --owner K7b-rework --state creature_3d_progress.json --budget 100` (token in `work/.lease_token`).

## State · 2026-11-25

**Installed, bound and captured** (stand-in, H-47). `export/hh_gloamer.glb` (skins gloamer_a/b/c) and
`export/hh_gloamer_sac.glb` (the C sac on `ThroatSac`) are installed in `output/hesper_hive/root`; `binding.yml` merges
(build.py: no warnings for this family); the KD hound stand-ins for HH Gloamer were removed from
`../hh_standins_kd/make_binding.py`; monsters.yml `gloamers` model note and height/radius set to this body
(140/50, 175/62, 201/72 at scales 85.7/107.2/123.2, the old accepted ones). Meshy: 10 of 100 credits (one 4K
retexture, `retexture_body_v1`, task 01a2128b-ffb3-7038-94bf-ae2fa8e8881e). Lease released 2026-11-25 (claim again to resume).

Look: tar-slick near-black hide (wet: roughness 0.28-0.55, engine specular on), ivory bone (teeth, claws, knuckles,
knees, brow), sickly green pores that glow per tier (pore patches factor-only + painted dots through the emission
mask, pulse 0.25/1.2 s), a maroon-to-green veined sac. Tiers by ramps only: A warm brown-black, B oily bronze-black,
C cold slate-black with the brightest pores and the sac.

| Measure | Before (old 1K body / 1K head) | After (one 2K set) |
| --- | --: | --: |
| Layout atlas (body, head 1.8x, pores, sac; texture_quality on the upload) | 46.5 % / 56.3 % | 67.9 % |
| Runtime body material (sac texels live in its own 512 map) | 46.5 % / 56.3 % | 60.2 % (equivalent 1,589 px vs 698 / 768); H-66 repack: 69.4 % (1,706 px) |
| Density spread p90/p10 | 2.61 / 1.18 | 1.20 (body) |
| Fragments | 6.9 % / 5.8 % | 0.2 % |
| Stretch p90 | 1.90 / 2.86 | 1.20 |
| Sac (attachment, own UVs kept) | 256 px, 91.7 % | 512 px, 91.7 % |

LODs (colour): 9,070 / 4,531 / 2,268 / 1,114 (LOD2/3 from `lod_repair_claude`, run `hesper_k7b_hh_gloamer`, r25_12
accepted, far levels only). Gates: nine source clips restored key for key (57 joints, max delta 0, review/
hh_gloamer_motion.json); winding 0 inverted closed parts (body, sac); floor audit no problems (standing -0.04, walking
-0.5..1.2, corpse 0.0 units); detached parts and clip shapes unchanged from the accepted old model (same mesh,
rig, weights and keys). Sheets: `review/tiers_abc.png` (rest, Blender, first ramps), `review/ingame/{outside,inside}/`
(summoned by id in New Sorpigal and Agar's lab). JSON: `output/hesper_hive/K7b/gloamer/after_hh_gloamer.json`.

## H-66 body repack · 2026-11-25 (K7b-gloamer-fix; DECISIONS H-66, H-29)

The v1 body material used 60.2 % of its 2K map because the sac's charts shared the layout only for the paint. The 137
body charts were repacked alone (`scripts/h66_repack.py`: sparrow, uv_atlas.py settings, one uniform scale x1.0733,
every chart a rigid similarity of its v1 place, residual 1e-14, no mirroring), so the head 1.8x ratio, spread,
fragments and stretch are unchanged by construction. No new Meshy credits: `scripts/h66_resample.py` carries the
retained 4K paint (colour, normal, roughness, metallic) and the v1 AO bake texel by texel through each chart's
transform (bicubic colour/normal, bilinear masks); the normal's xy turns with the chart (by -theta: Meshy's maps are
+y-down; normal_map_convention measure -0.999 -> -0.982, the runtime conversion again measures -0.80 as in v1).
`scripts/h66_apply_uv.py` writes the new UVs into `work/uv.blend`; then `build_runtime.sh textures` and `body` as
before (compose -> grade -> gutter fill on `work/h66_layout_gltf.npz` -> v1 ramps kept, since ramps map paint
colours -> export -> LOD1 -> variants -> lod_repair r25_12 accepted far only -> emission -> clips restored (max delta
0) -> winding 0). The sac (`export/hh_gloamer_sac.glb`, its own 512 maps) is unchanged; `build_runtime.sh sac` now
reads the v1 atlas maps in `textures/v1/`.

| GloamerSkin_A (runtime, texture_quality.py) | v1 | H-66 |
| --- | --: | --: |
| Atlas | 60.2 % | 69.4 % |
| Equivalent size | 1,589 px | 1,706 px |
| Density p50 | 1,669 | 1,792 |
| Spread / fragments / stretch p90 | 1.20 / 0.2 % / 1.20 | 1.20 / 0.2 % / 1.20 |

Reviews: `review/h66_before_after.jpg` (Cycles, rest pose, same cameras on neck, back and forearm; v1 vs H-66 and 2x
crops: same paint detail and relief, no new seams), `review/ingame/sheet_v2.jpg` (same cameras as `sheet.jpg`;
v1 captures in `review/ingame/v1/`). v1 state kept in `work/v1/`, `textures/v1/`, `export/v1/`. JSON:
`output/hesper_hive/K7b/gloamer_h66/after_h66_hh_gloamer.json`. Installed with `--root output/hesper_hive/root`;
build.py: no Gloamer warnings.

## Before (texture_quality.py, old export, LOD0)

| Set | Atlas | Spread | Fragments | Stretch p90 |
| --- | --: | --: | --: | --: |
| GloamerBody_A (1K) | 46.5 % | 2.61 | 6.9 % | 1.90 |
| GloamerHead_A (1K) | 56.3 % | 1.18 | 5.8 % | 2.86 |
| GloamerSac_A (256, attachment) | 91.7 % | 1.64 | 0 % | 1.38 |

JSON: `output/hesper_hive/K7b/gloamer/before_*.json`.

## Pipeline (scripts/, Blender steps through `scripts/step.sh <script> [args]`)

1. `import_base.py`: source GLB LOD0 body + rig + clips -> `work/base.blend` (welded); sac placed at the ThroatSac
   rest transform as object `Sac`; `work/sac_rest.npz`.
2. `render_rest_views.py <out> 1024 1536 Gloamer Sac`: clay renders of the real mesh (five views) = shape authority for
   the Codex masters (`references_hd/inputs/`).
3. Codex masters: `references_hd/CODEX_BRIEF.md`.
4. `uv_layout.py` (then the H-66 repack, `h66_repack.py` -> `h66_resample.py` -> `h66_apply_uv.py`, see above): one 2K atlas for body + head (1.8x) + pores + sac -> `work/uv.blend`, `texturing/gloamer_upload.glb`
   (never re-run once uploaded).
5. `uv_recover.py`: the first uv_layout run exported the upload, then failed before saving `work/uv.blend` (an
   active-object bug, fixed); this re-joins and copies every corner UV from the frozen upload (0 unmatched).
6. Meshy `requests/retexture_body_v1.json` (meshy-7, 4K, PBR, original UV, masters 01/03/02/04).
7. `post_uv.py Gloamer Gloamer_Rig gloamer Sac`: `work/uv3d.npz` + AO bake.
8. `build_runtime.sh [textures|body|sac|all]`: `compose.py` (classes: hide, sac, pores, bone, mouth) -> grade ->
   gutter fill -> `tier_ramps.py` -> export (`export_glb.py`: GloamerSkin_A + GloamerPores_A) -> prepare -> LOD1 ->
   shadow tuck -> region variants -> lod_repair -> emission -> strip far emission -> `restore_motion.py` -> winding;
   sac: `attachment_maps.py` (atlas -> its own UVs) -> `att_material.py` -> prepare -> variants -> emission.
   `patch_ramps.py <glb> <ramps.json>` swaps ramps in built GLBs without a rebuild (used once for stronger tiers).
9. Install: `python3 tools/install_model.py export/<glb> --world hesper --root output/hesper_hive/root`; captures:
   `python3 output/hesper_hive/K7b/capture_k7b.py gloamer` (ids 10130-10132).
Heavy steps ran chained inside one held slot (`NO_SLOT=1`, `output/hesper_hive/K7b/queue*.sh`).

## Decisions taken (cheaper to undo; for the lead)

- The masters are Codex paint-overs of clay renders of the real mesh (`references_hd/inputs/`), not of the old
  masters: the old masters no longer match the mesh (arms lengthened 2.4x after Smart Topology). Silhouette IoU
  0.93-0.97 per view.
- Body and head 1K sets merged into one 2K set (head 1.8x denser) and one Meshy job, instead of two jobs and a head
  turnaround; the sac is painted in the same job and resampled to its own 512 map.
- Not checked in the browser viewer (`check_viewer.mjs`): the mesh, rig and clips are the accepted old ones, only maps
  changed; the native captures are the look check.

## Tier colours since 2026-11-25 (lane KC, DECISIONS H-77)

The ramps and glow colours of the skins the Hesper game binds are set after export by
`level_generation/projects/hesper_hive/tools/kc_apply.py` (SKINS), which also renormalises the shared HSD body mask
and gives the Pit Lord armour its pl_a/pl_b/pl_c variants. After re-exporting a model listed there, run
`kc_apply.py build <model>` and `kc_apply.py install <model>` instead of installing the export directly, or the
installed tiers fall back to the old red ramps.
