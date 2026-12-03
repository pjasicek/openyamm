# MM7 Swordsman, Guard and Adventurer

A3 pilot, approved and installed 2 December 2026. [Body and unchanged sword](export/) · [three installed bindings](integration/mm7_actors.yml) · [backups](work/before_rework/).

| Measurement | Before | Installed |
|---|---:|---:|
| Attack / MM9 biped median | 0.79 | 1.09 |
| Attack spine excess | +7.7 pp | +3.3 pp |
| Worst excess across ten clips | +9.7 pp, Death spine | +8.6 pp, Death arm |
| Atlas coverage / fragment area | 41.8% / 6.1% | 65.4% / 0.3% |
| Loaded finger web | 5.69× | 1.42× |
| Thumb radius on 13 mm grip | 23.12 mm | 14.05 mm |
| Body and shadow triangles | 8072/4036/2018/1009 | 8072/4036/2017/1009 |
| Joints | 57 | 59 |

Clan Soldier’s **Hattack1** supplies the one-handed slash. Its 133 ms lunge and 320 ms impact map to a planted step and MM7 contact at 0.750 s. Recovery ends at 1.230 s. Hit and Death each take 0.750 s. At scale 119 the corrected walk/jog/sprint strides are 1.7013/1.9894/2.9207. Neck and head look independently of the sword.

The [five masters, head set and paints](review/gates/input_sha256.txt) retain the bearded face, helmet, coif, bare arms, vambraces, gauntlets and native ramps. **Meshy spent 0/45 credits.**

Review found a crossguard striking the knee, trousers breaking through the hem and the empty shield hand raised after death. Final 48 Hz sweeps clear all three. The sword settles 14 mm above the floor.

[Viewer](http://127.0.0.1:8912/level_generation/creatures/mm7_m406_rework_codex/review/viewer/?tier=0&role=standing&t=0.2&view=three-quarter#mm7_m406) · [tiers](review/tiers.jpg) · [grip/face](review/details.jpg) · [motion/corpse](review/motion.jpg) · [Emerald Island](review/game/out.jpg) · [Dragon’s Lair](review/game/in.jpg).

The [initial pilot](review/gates/handoff.json) passed 33 viewer switches, 276 MM7 descriptors and 647 cross-world bindings. [LOD scores](review/lods/scores.tsv). Initial source SHA-256 `b134c4f7de76ecfdb501f7b8712edacf928443a292b93aacd936003d915a22a4`. [Cook and sword hashes](review/gates/handoff.json).

The [head-bob review and video](review/head_bob/README.md) cover the installed revision `664a162455fd64c0e8f320f344ef56e33426f82f38d0e0d780d663ec6793f88b`. The two-step pelvis and planted-boot solve applies to Walking, Jog, Running and Sprint.

## Installation on 2 December 2026

The approved body and all twelve runtime textures match the final private desktop cook. The source and runtime swords retain their pre-rework hashes. The three Swordsman bindings now use the fitted spine and look nodes, the 0.750 s impact and the remeasured walk, jog and sprint strides. The original source and exact binding entries are in [work/before_rework](work/before_rework/). [Installation receipt](review/installed/receipt.json)

Direct measurements on the installed source reproduce helmet travel of 6.05 cm Walking, 6.87 cm Jog and 9.15 cm Sprint. All three descriptors passed floor, Standard and MAW gait, and stride checks. The [48 Hz hand and forearm sweep](review/installed/hands.json) measured zero body penetration in all ten clips. The attack motion ratio is 1.090, and the worst regional deformation above Standing is 8.6 percentage points in the Death arm. [Installed locomotion](review/installed/installed_gaits.json) · [Installed motion audit](review/installed/mm7_m406.json)

The MM7 validator accepted 276 descriptors on 71 models, and the shared actor regression built 647 descriptors on 185 models with zero failures. The normal viewer passed all 33 model and clip switches. Seven Emerald Island captures show all three installed tiers with their swords, including Walking, Jog and Sprint. [Validator](review/installed/validator.log) · [Regression](review/installed/regression.log) · [Viewer check](review/installed/viewer.json) · [Game captures](review/installed/game/roles.jpg)

Both the LOD rebuild and the animation update reapply the approved gait correction. To replay only that correction from the archived first pilot, run the command in the [head and foot review](review/head_bob/README.md).
