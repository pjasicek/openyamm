# MM6 Follower of Baa • PeasantM3 A/B/C

The single Astra session is `01a28f40-4d72-7b63-8dd4-ea3d270eb0d0` (gpt-6.3-astra, xhigh).
See [brief](BRIEF.md) and [lead workflow](../astra_prompts/ORCHESTRATOR.md). Reuse this session for each review.
The S4B worker exited normally. `astra_s4b.pid` is historical. Claim the mm6:mep lease before further work.

| Step | State | Files |
|---|---|---|
| Baseline | All three tiers, 2 m face, fight and death captured | review/ingame/before{,_2m,_fight} |
| Masters | Five original body views and four head views from mm6_mep_codex. Head sources are 627² crops of the accepted 1254² sheet, scaled to 1254² for alignment | references_hd, creature_3d_progress.json |
| Motion | MM9 source clips selected for audition, including Lich King staff strike and spell, Guard gaits and Dook Militia fall | BRIEF.md |
| Model | 11,908 triangles. All five pose-matched silhouettes pass. 00, 03 and 04 fall short in a fixed rest pose. Lip and tail refined during rigging | review/STAGE1_REPORT.md, lead_briefs/LEAD_REVIEW_S2.md |
| Rig and MM9 animation | 109 joints including sockets. 12 actions. 960 tests clear. Strides and impact times retained | review/STAGE2_REPORT.md |
| Refinement | 8,640 look samples clear at ±40°/16°. Tail curves over collar, tassels land, beard follows chin | review/STAGE2B_REPORT.md |
| Paint | 20 credits, two 4K Meshy-7 retextures. Three palettes reviewed | review/STAGE3_REPORT.md, review/s3/01_distance.png |
| Export | Selected 10,300 / 4,768 / 1,960 / 1,000 colour and shadow levels. Two packed Blender masters | export/mm6_mep.glb, export/mm6_mep.blend, export/mm6_mep_full.blend, review/STAGE4_REPORT.md |
| Install | Installed on 2026-12-20 for 613–615. Same staff, scale, sockets, strides and impact times. Head turns limited to ±40°/16° | review/lead/actors.yml, review/gait/delivery.json |
| Initial install checks | All-world validation accepted 1,382 bindings. Viewer passed 192 switches. 191 actor tests passed and two known failures remain. | review/lead, review/s4, review/viewer/index.html |
| Cooks | Desktop and Android, body and staff. Verified two models and 36 textures per profile with zero problems. | review/gait/android.log, review/gait/cook.log |
| Art review | Lead reviewed the installed game. User acceptance pending | review/ingame/after/01-close.png, review/ingame/after_2m/01-close.png, review/ingame/after_fight/fight_11.png |

## Selected revision

The installed source SHA-256 is `9efa57b581b7771830a8f982dd9ff2919305ee321f2554ed91e7b9b36dbc571d`.
The gait revision changes Walk2, Jog and Sprint only. See `review/gait/gait.mp4` for a slow
comparison of the game captures. Each side is a separate run, so individual frames can differ in phase.
Eye travel from side to side fell from 6.8 to 3.5 cm walking and 19.3 to 5.1 cm jogging.
Mean ankle separation fell from 29.3 to 20.5 cm. From the first sample within 1 cm of
the ground to mid-stance, the walking sandals now advance less than 1 mm.
See `review/gait/measured.txt` for the 480-sample measurement per cycle.

The revised export passed the pose, grip, stride, floor, viewer and MM6–MM8 actor binding
checks and both model cooks. Current receipts are in `review/gait`. The full suite and
all-world results below belong to the initial install. For a gait-only rollback the previous
source is `work/before_gait/mm6_mep.glb`. The bindings and textures stayed the same.

Astra completed the interrupted export. The lead changed LOD1 to protect the UV boundaries
and eyes, regenerated the export and viewer, then installed with `tools/install_model.py`.
See [rebuild instructions](NOTES.md) and [progress](creature_3d_progress.json).
Two earlier 4K paint jobs used 20 of the 60 credits. Finishing the model used no new credits.

The 13.5% saving compares the new 11,908-triangle master to its 10,300-triangle export.
The previous model used 6,236 triangles. The 9,750 trial pinched the shins and changed
the crown. The selected close model preserves the facial features, fingers, beard and sleeves.
The grip and face samples match the full-detail game render at 2 m. Fine turban folds differ.
The Android overlay was verified on the host. No APK or phone test was run.

## Review and rollback

The full suite also reports failures present in the 2026-12-19 run at
`../mm7_m342_astra/review/actor_suite.log`. The 107 map reports match line for line.
All are in MM9, Xeen and Hesper. See `review/lead/suite.log`.

- [FAIL] every_map_loads_and_builds_its_actor_models - 107 map or actor model problems
- [FAIL] hostile_actor_uses_long_party_acquisition_despite_short_relation - hostile actor did not engage the party despite long acquisition range

Compare `review/ingame/before` and `after` (Fanatic, Mystic and Follower from left to right).
The `_2m`, `_indoor`, `after_look`, `after_fight`, `shadows` and `lod1`–`lod3` folders
cover close-ups, room lighting, tracking, combat, shadows and forced distance levels.
The full-detail reference captures are in `preview_ref` and `preview_ref_2m`.
The 4,500-triangle LOD1 in the worker's last message is historical.

The previous source and its three binding rows are in `work/before_install`.
For a rollback, install that source via `tools/install_model.py` and restore only those
three rows. Recook Android with `tools/cook_models.py --profile android --only 'worlds/mm6/models/mm6_mep*.glb'`.
