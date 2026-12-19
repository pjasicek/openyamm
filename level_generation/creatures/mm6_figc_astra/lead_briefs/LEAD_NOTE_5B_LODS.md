# Lead note for the 5b export: smaller far LODs

Change `--ladder 0.35/0.20` to `--ladder 0.25/0.125` in `scripts/build_runtime.sh`: LOD2 about 3,000 triangles, LOD3 about 1,500, as on the guard (2,987 / 1,493).
Tested on the installed stage 5 file (`work/lod_test/`, `review/lods/far_counts.png`), outline % / colour difference at the switch size:

| LOD2 / LOD3 | LOD2 at 180 px | LOD3 at 72 px |
|---|---|---|
| 4,198 / 2,399 | 1.6 / 8.0 | 2.5 / 4.8 |
| **3,000 / 1,499** | 2.3 / 8.9 | 2.8 / 6.1 |
| 2,399 / 1,200 | 2.8 / 9.3 | 3.4 / 7.1 |
| 1,678 / 839 | 3.4 / 10.6 | 3.7 / 8.0 |

Gate: 6 / 16 and 13 / 19.5. At 2,399 the sash starts to break up at LOD2, so stop at 3,000. Then run the steps after it as usual (filtered mail and steel, region means, shadows, joined shoulder at each LOD).
