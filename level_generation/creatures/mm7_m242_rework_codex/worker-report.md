The **A16 MM7 Ghost pilot is ready for review**. The Shade, Specter and Ghost retain their original skins and 1.164-second impact timing. Both hands now have five articulated claws at every LOD.

[Compare the strike](http://127.0.0.1:8912/level_generation/creatures/mm7_m242_rework_codex/review/viewer/?tier=1&role=attack_melee&view=three-quarter&t=0.6847#mm7_m242) · [Watch the hover and collapse](/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m242_rework_codex/review/hover-collapse.mp4) · [In-game comparison](/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m242_rework_codex/review/game/out.jpg) · [Review report and candidate GLB](/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m242_rework_codex/REPORT.md)

| Measure | Before | Candidate |
|---|---:|---:|
| Attack motion ratio | 0.871 | **0.925** |
| Worst regional deformation excess | 11.0% | **8.4%** |
| Worst sampled robe crossings at LOD0 | 312 | **0** |
| Corpse height | 0.858 m | **0.552 m** |

All four visible LODs had zero sampled hand, forearm or free-robe crossings. The viewer exited **0** after 24 switches. The isolated engine regression passed **647 descriptors on 185 models**. Meshy spend was **0 credits**.

**Open for approval.** Restoring the distant claws increased their triangle counts. The shared runner exits **1** on those budgets and palm-to-thigh checks. Foot-sole checks are unverified on this legless creature. The pilot is staged only. [Verification receipt](/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m242_rework_codex/review/metrics/review-receipt.json)