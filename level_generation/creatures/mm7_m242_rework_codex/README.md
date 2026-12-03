# MM7 Shade, Specter and Ghost — A16 donor pilot

The user-approved first correction was installed on **2026-12-03** for Shade, Specter and Ghost. Its desktop body and 12 linked texture maps match the privately reviewed cook. All three live MM7 bindings already matched the reviewed rows. The matched outdoor and distance-switch captures show the three shroud colours and their airborne silhouettes. The installed MM7 validator loaded 276 descriptors on 71 models with zero refusals. [Installation and hashes](review/installed/install.json) · [Installed validator](review/installed/mm7-validator.log)

The review export is [mm7_m242.glb](export/mm7_m242.glb). The [comparison viewer](http://127.0.0.1:8912/level_generation/creatures/mm7_m242_rework_codex/review/viewer/?view=three-quarter&t=0#mm7_m242) opens the saved December 2 source and the candidate with the same camera. The tier selector switches between the three MM7 skins. The same URL accepts `lod=1`, `lod=2` or `lod=3` for the distant meshes.

## Source and rig

The [native frames](review/native.jpg) show the reaching idle, flight with a horizontal train, overhead claw raise, forward strike and falling shroud. The [five selected HD masters](review/hd.jpg) supply the hood profile, exposed sternum, segmented claws and torn back silhouette. The November texture pass supplies the skin masks, palette ramps, skull paint, UV layout and material contract. The two starting GLBs and all three binding rows are in [before_rework](work/before_rework/).

The mesh starts from the uncooked December 2 source. The build fits the reflected MM9 GHOST joint frames to the MM7 pelvis, spine, measured arm segments, wrists and skirt. It retains the required `B_Spine`, `B_Neck` and `B_Head` names. The [fit receipt](review/metrics/fit.json) gives the fitted bases and the measured joint positions for the proximal, middle and terminal phalanges of each digit. Each carpal and phalanx follows one joint. The forearm bends in the plane of the measured elbow and retains pronation.

Standing uses `standair`, Walking uses `Flap`, Attack uses `HattackAir1`, Hit uses `winceAir1` and Fidget uses `fidgetair1`. The travel pose keeps the native forward-reaching body and trailing hem. GHOST's detached head has more freedom than the MM7 cowl. The fitted skull takes a limited facing and lifting motion in the MM7 neck frame. GHOST has no death clip. The build retains the MM7 collapse, then settles the outstretched claws, skull and six robe columns onto the floor. BANSHEE's effect-driven death and fall clips were inspected during selection.

The distal robe strips keep their source shape and share the trailing cloth motion. The fitter separates touching strips along the depth axis, using each pair's overlap in width and height. On LOD0 it shifts 66 UV-split vertices by at most 8.8 mm. The fitter also draws the side strips of each sleeve inward and back where the forearms pass. The [sleeve measurements](review/metrics/sleeve-fit.json) record the displacement for each visible and shadow mesh. The skull and rib cage retain their original rest geometry. The shoulder fit measures each forearm against the upper cape and smooths the clearing swing over each action. After the native collapse the model rolls face up and settles on the broad side of the shroud. The [resting plane](review/metrics/corpse-settle.json) comes from the full posed surface.

The source had no right-hand triangles at LOD2 or LOD3. The pilot restored 30 rigid phalanges, each bound to its own joint. Review 1 keeps those triangles, UVs and weights exactly, including their shadow partners. The shroud reduces progressively from LOD0. Each edge collapse is scored against ten projected views of Standing, Walking, Attack and Dead. One- and two-triangle open tatters survive reduction. Both far palms use native carpal paint, and the cowl, lining and skull sample separate islands of the native far atlases. [Hashed pilot rollback](work/before_review1/hashes.txt) · [LOD construction receipt](review/metrics/review1-lods.json)

The right-claw `Rattack` event at 0.400 s maps to the bound 1.164 s. Both attack roles and cast share Attack. The candidate uses the [three original binding rows](work/before_rework/mm7_actors.yml), scale 91.4, Walking as the run clip and stride 2.63 m. Xeen's namesake uses a separate GLB. The approved body is installed in MM7.

## Review 1 verification

The review candidate is ready. Colour and shadow triangle counts are 6,696 / 3,277 / 1,666 / 663. The exact staged actor regression passed all 647 descriptors. The 32 raw palm-direction failures and 24 foot-dependent unverified rows remain visible in the shared report.

The [review report](REPORT.md) records the current export hash, triangle counts, silhouette and paint measurements at the three engine switch sizes, signed clearance at every flagged palm pose, deformation and staged game results. The [pilot report](work/before_review1/REPORT.md) records the preceding candidate. The original source, cooked body and binding rows are retained in [before_rework](work/before_rework/).

## Review and reproduction

Run from the repository root with the existing lease and the repository review server on port 8912. The project job wrapper sets the numerical library thread count, serializes this project and calls the required shared heavy-slot wrapper. Blender runs headless through the creature launcher. Game validation uses a project-local cooked model and asset root.

```sh
p=level_generation/creatures/mm7_m242_rework_codex
"$p/scripts/review1.sh"
```

### Evidence

| Review | Files |
|---|---|
| Matched poses for every skin | [Shade](review/a.jpg) · [Specter](review/b.jpg) · [Ghost](review/c.jpg) |
| Sampled motion against the saved source | [Flight](review/Walking.jpg) · [Strike](review/Attack.jpg) · [Collapse](review/Death.jpg) · [full hover, flight and collapse film](review/hover-collapse.mp4) |
| Close and far detail | [Hood, claw and corpse](review/details.jpg) · [forced LOD1–3](review/distant.jpg) |
| Engine, all three actors in the same frame | [Emerald Island](review/game/out.jpg) · [Dragon’s Lair](review/game/in.jpg) · [forced engine LODs](review/game/lods.jpg) |
| Real switch sizes and flagged hand poses | [Switch scores](review/switch/scores.tsv) · [Exact-size outlines](review/switch/at-distance.png) · [Staged engine pairs](review/game/switch.jpg) · [Posed palms](review/palm-surfaces.jpg) · [Signed distances for all 32 rows](review/metrics/review1-palms.json) |
| Free strips, rigid limbs and timing | [Cloth crossings](review/metrics/cloth-candidate.json) · [arm crossings](review/metrics/arm-crossings.json) · [joint gaps](review/metrics/joint-gaps.json) · [right-claw impact](review/metrics/impact.json) · [cowl edges](review/metrics/hood-peak.json) · [nearest adjacent bone surface](review/metrics/fragment-neighbors.json) |
| Validation | [Shared Blender gates](review/gates/gates.md) · [viewer check](review/metrics/viewer-check.json) · [every-binding regression](review/metrics/engine-regression.log) · [cross-checked receipt](review/metrics/review-receipt.json) |

The captured camera and facing match across each before/after pair. The browser views give exact animation fractions. The engine tours request real clips and capture after elapsed game time. Their logs and mounted-source hashes are beside the individual PNGs. The forced-LOD viewer records each rendered skinned mesh's height to verify that its Dead frame actually deforms. To serve the viewer on a machine without the project server, run `python3 -m http.server 8912 --bind 127.0.0.1` from the repository root.

The primary 2048 px atlas is the atlas named in the brief. The saved 512 px and 256 px far atlases use their own layouts. Compare [their original utilization](review/metrics/atlas-before.txt) with the [candidate measurements](review/metrics/atlas.txt).

The [source and installation check](review/metrics/source-check.txt), [texture audit](review/metrics/atlas.txt), [winding result](review/metrics/winding.txt), [motion comparison](review/metrics/comparison.json), [native timing](review/metrics/native-timing.json), [numeric gate report](review/gates/gates.md) and [private game captures](review/game/) are stored with the project. Every model and texture input already existed locally. The [project credit record](creature_3d_progress.json) has zero paid jobs.
