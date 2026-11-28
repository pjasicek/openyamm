# hh_crawler_claude: acid crawlers A/B/C (Hesper map 1, lane K7b, D04 Spawning Pits / D06 Gullet)

**Stand-in (DECISIONS H-47):** the old `../hes_crawler_claude/` body (7,529 triangles, 29 rigid pieces, 29-bone rig,
nine clips, `Socket_Mouth`), B's egg pods and C's six acid sacs, re-UVed and repainted by the H-4 route;
`hes_crawler_claude/` stays untouched (exports copied to `source/`). New look: purple-black faceted chitin plates, dark
red flesh, bone legs and mandibles, acid-green glowing sacs and mouth. Descriptors `HH Crawler A/B/C` (KD rows,
monsters.yml family `crawlers`, block 10090: Acid Crawler L50, Bile Crawler L60 with the pods, Corroder L70 with the
sacs).

Lease: `python3 tools/creature_workspace.py claim --project level_generation/creatures/hh_crawler_claude --identity
hesper:hh_crawler --owner K7b-rework --state creature_3d_progress.json --budget 100` (token in `work/.lease_token`).

## State · 2026-11-25

**Installed, bound and captured** (stand-in, H-47). `export/hh_crawler.glb` (skins crawler_a/b/c),
`hh_crawler_pods.glb` (B, node `Pods`) and `hh_crawler_sacs_{f,m,r}.glb` (C) are installed in
`output/hesper_hive/root`; `binding.yml` merges; the `HH Crawler` stand-ins were removed from
`../hh_standins_kd/make_binding.py` (re-run, then `build.py`: no warnings for this family); monsters.yml `crawlers`
model note and height/radius set to this body (45/40, 60/50, 65/60 at scales 100/125/150). Meshy: 10 of 100 credits
(one 4K retexture, `retexture_body_v1`, task 01a212b7-c38a-727b-8dd9-e6b8cfd077bb). Lease released 2026-11-25 (claim again to resume).

Look: purple-black faceted chitin plates, dark red-maroon flesh, ivory bone legs and mandibles, acid-green glowing side
sacs, mouth and throat (emission mask, pulse 0.2/2.5 s), yellow-green egg pods. Tiers by ramps only: A purple-black /
maroon / ivory / green, B umber-bronze / burnt red / yellowed bone / yellow-green bile, C indigo-black / crimson /
grey-violet bone / bright lime.

| Measure | Before | After |
| --- | --: | --: |
| Layout atlas (body, head 1.5x, pods, six sacs; on the upload) | 47.3 % | 73.0 % |
| Runtime body material (attachment texels live in their own maps) | 47.3 % (equivalent 1,408 px) | 65.0 % (1,652 px) |
| Density spread p90/p10 | 1.07 | 1.21 |
| Fragments | 5.7 % | 0.2 % |
| Stretch p90 | 1.11 | 1.22 |
| Pods / sacs (attachments, own UVs kept) | 256 px | 512 px, resampled from the 4K paint |

LODs (colour): 7,529 / 3,763 / 1,882 / 938 (LOD2/3 from `lod_repair_claude`, run `hesper_k7b_hh_crawler`, r25_12
accepted). Gates: nine source clips restored key for key (29 joints, max delta 0, review/hh_crawler_motion.json);
winding 0 inverted closed parts on all five GLBs; floor audit no problems (standing +0.02..0.06, walking -0.25..0.03,
corpse 0.0 units); mesh, rig, weights, sockets (`Socket_Mouth`) and attachment nodes unchanged from the old model.
Sheets: `review/tiers_abc.png` (rest, Blender, first ramps: the plates read red there, fixed by the stronger chitin
hue), `review/ingame/{outside,inside}/` (`actor spawn` by id 10090-10092 in New Sorpigal and Agar's lab).
JSON: `output/hesper_hive/K7b/crawler/after_hh_crawler.json`.

## Before (texture_quality.py, old export, LOD0)

| Set | Atlas | Spread | Fragments | Stretch p90 |
| --- | --: | --: | --: | --: |
| Crawler_A (2K body) | 47.3 % | 1.07 | 5.7 % | 1.11 |
| Crawler_Pods (256, seven pods share one UV) | 83.3 % (sum 583 %) | 1.54 | 0 % | 2.28 |
| Crawler_Sacs (256, sacs share UVs) | 83.3 % (sum 500 %) | 1.51 | 0 % | 2.53 |

JSON: `output/hesper_hive/K7b/crawler/before_*.json`.

## Pipeline (scripts/, Blender steps through `scripts/step.sh <script> [args]`)

1. `import_base.py`: source LOD0 body + rig + clips -> `work/base.blend` (welded); pods/sacs placed at their node
   rest transforms as static objects; `work/att_<node>.npz`.
2. `render_rest_views.py <out> 1536 1024`: clay renders = shape authority for the Codex masters.
3. Codex masters: `references_hd/CODEX_BRIEF.md`.
4. `uv_layout.py`: one 2K atlas for body (head 1.5x) + pods + sacs -> `work/uv.blend`, `texturing/crawler_upload.glb`.
5. Meshy `requests/retexture_body_v1.json` (meshy-7, 4K, PBR, original UV, masters 01/03/02/04).
6. `post_uv.py Crawler Crawler_Rig crawler Pods Sacs_F Sacs_M Sacs_R`: `work/uv3d.npz` + AO bake.
7. `build_runtime.sh [textures|body|att|all]`: `compose.py` (classes: chitin, flesh, bone, acid, pods) -> grade ->
   gutter fill -> `tier_ramps.py` -> export (60 Hz) -> prepare -> LOD1 -> shadow tuck -> region variants -> lod_repair
   -> emission -> strip far emission -> `restore_motion.py` -> winding; attachments: `attachment_maps.py` ->
   `att_material.py` -> prepare -> variants (same ramps) -> emission. `patch_ramps.py` swaps ramps in built GLBs.
8. Install with `tools/install_model.py ... --world hesper --root output/hesper_hive/root`; captures:
   `python3 output/hesper_hive/K7b/capture_k7b.py crawler`.

## Decisions taken (cheaper to undo; for the lead)

- Masters are Codex paint-overs of clay renders of the real mesh with its pods and sacs mounted (the old masters had
  wrong leg counts); IoU 0.97-0.98 per view.
- Pods and sacs folded into the body's atlas and the one Meshy job, then resampled onto their own UVs (512 px), so
  the attachments keep their geometry, LODs and node; they take the same tier ramps.
- monsters.yml heights/radii lowered to the low body (KD's 90-110 were the hound stand-in's).

## Tier colours since 2026-11-25 (lane KC, DECISIONS H-77)

The ramps and glow colours of the skins the Hesper game binds are set after export by
`level_generation/projects/hesper_hive/tools/kc_apply.py` (SKINS), which also renormalises the shared HSD body mask
and gives the Pit Lord armour its pl_a/pl_b/pl_c variants. After re-exporting a model listed there, run
`kc_apply.py build <model>` and `kc_apply.py install <model>` instead of installing the export directly, or the
installed tiers fall back to the old red ramps.
