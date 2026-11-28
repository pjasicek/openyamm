# hh_pitlord_armour_reduce_mr: Pit Lord armour and scythe reduction (lane MR, 2026-11-27)

Rigid add-ons of `hh_kreegan_lords_claude` (horns crest, pauldrons, bracers, greaves, scythe) for HH Pit Lord A/B/C and
Pit Lord II A/B/C. Body `hh_pitlord.glb` (9,411) untouched. No Meshy credits, nothing installed.

## Result (runtime counts: kc_apply build + backface split, as installed)

| Part | LOD0-3 before | LOD0-3 after |
| --- | --- | --- |
| horns | 2500 / 1250 / 624 / 306 | 1245 / 622 / 312 / 152 |
| pauldron_l / _r | 2522 / 1259 / 639 / 346 | 1310 / 662 / 377 / 188 |
| bracer_l / _r | 1681 / 859 / 433 / 224 | 883 / 461 / 251 / 97 |
| greave_l / _r | 1637 / 825 / 430 / 214 | 906 / 458 / 239 / 134 |
| scythe | 4042 / 2104 / 1056 / 419 | 1950 / 974 / 487 / 290 |
| add-ons LOD0 | 18,232 | 9,391 |
| descriptor LOD0 | 27,643 | 18,802 |

The 15,000 target (add-ons about 5,600) is not reached cleanly: see "Lower steps tried".

## Route (`scripts/`)

1. `dump.py`: welded LOD0 of the single-side sources, wedge UVs, components, bone flag (kc_apply plate mask).
2. `vis_scene.py` + `vis_rays.py` + `vis_summary.py`: per face, how many of 96 directions see it over 15 poses (body +
   all add-ons); hidden and dim faces form their own groups.
3. `reduce.py` with `hecollapse.py`: chart-guarded half-edge collapse per group (every corner stays a source vertex
   with its source UV; seams slide only along themselves; every new UV triangle tested on its own chart's raster),
   group borders, open rims and kept groups fixed, then error-lock rounds (source vertices more than 1 cm from the
   reduced surface are fixed and the cut rerun; 1.9 cm on the 2 m scythe). Groups: `scripts/specs/H.json`. The
   MeshLab texture-aware collapse (`RED_ENGINE=meshlab`) left 41-99 LOD0 faces off their charts and cut the bracer
   spike tips by 5 cm; not used.
4. `blend_lods.py`: LOD1-3 by the project's prop route (Decimate collapse 0.5 / 0.25 / 0.12, UVs kept) with cone
   apexes and bounding-box extremes protected by an inverted vertex group.
5. `glb_build.py`: geometry into the source GLB (materials, images, node byte for byte); smooth normals as the source.
6. `fit_parts.py` (project copy): fitted exports with the installed placement (computed from the unreduced sources).
7. `kc_build.py`: kc_apply `build_armour` unchanged into `work/kc_install/` (byte-identical to the KC install on the
   unreduced exports).

`scripts/finish.sh H` rebuilds `export/` from the dumps.

## Lower steps tried

Sets A/B/C/F (`scripts/specs/`): MeshLab cuts to 6.3-8.2k add-ons. Close-ups showed lumpy pauldron plates, softer horn
ridges and shine on the crest at the B/C level, UV escapes at every step, and the bracer spike tips cut by 5 cm.

## Rollback

`work/before/` holds the project exports, the KC install copies and the `assets_source` copies of all eight add-ons.
