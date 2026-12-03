# MM7 Peasant Human1 Male · walk revision 1

[Review the four-second pilot/revision comparison](review/walk_revision1/walk_1x.mp4) · [Open the interactive viewer](http://127.0.0.1:8912/level_generation/creatures/mm7_m352_rework_codex/review/viewer/?baseline=v1&role=walking&view=three-quarter#mm7_m352) · [Candidate GLB](export/mm7_m352.glb)

The civilian now walks at 0.992 cycles/s at the Standard wander speed of 140 game units/s. The private game selected Walking at that speed three times. The stationary review clip runs at one cycle/s, matching the native sprite sequence. The viewer clock measured 0.9995 cycles/s. The fixed-camera comparison contains 192 frames at 48 fps.

| Measure | Pilot | Revised |
|---|---:|---:|
| Peak left-hand second difference, mm/frame² at 48 Hz | 157.47 | 9.05 |
| Peak skinned-surface p99, mm/frame² | 201.53 | 20.06 |
| Forward stance drift per boot | 34.46 mm | 3.98 mm |
| Minimum left knee flexion | 0.19° | 31.81° |
| Motion score against biped attacks | 0.91 | 0.49 |

The raw walk3 donor scores 0.528 on the attack scale. Remaining lateral stance travel is 14.0 mm left and 5.77 mm right. Both attack aliases use Walking. All six other clips are byte-identical to the pilot. All seven clips match the private cook. Arms, floor, gait, winding, ten staged bindings, 72 viewer switches and the 647-descriptor regression passed. The source reproduced byte for byte. The original close-up wrist faceting remains visible. Spending remains 20 credits. The candidate is staged for review.

[Detailed measurements and reproduction](review/walk_revision1/report.md) · [Capture and runtime receipt](review/17_review_receipt.json)
