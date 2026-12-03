# Creature rework handoff · 2026-12-03

Production is paused at the user's request. All six workers exited after saving their work. Their model leases are held. On resumption, reuse each existing project, lease and Codex session. Each checkpoint below includes the command.

| Model | First task on resume |
|---|---|
| [MM8 Lizardman Warrior](../mm8_m404_rework_codex/CHECKPOINT.md) | Review the remaining 265 physical-check failures on the corrected private model, especially the sword grip, garment intersections and release in Death. |
| [MM7 Devil](../mm7_m178_rework_codex/PAUSED.md) | Fix the reduced-eye sampling check, then verify the foot plants and claw clearance on the staged correction. |
| [MM6 Harpy](../mm6_hrp_rework_codex/CHECKPOINT.md) | Compare the trial's wing silhouettes with the installed model at the actual mesh-switch distances across all tiers. |
| [MM7 veiled townswoman](../mm7_m372_rework_codex/CHECKPOINT.md) | Cook the second trial and check its nine MM7 bindings and Xeen's Princess Sheewana before installing this approved-family rollout. |
| [MM7 Goblin Fighter](../mm7_m246_rework_codex/PAUSED.md) | Verify the fitted export, finish the outstanding build and run the physical and game checks. |
| [MM6 Bat](../mm6_bat_rework_codex/CHECKPOINT.md) | Inspect the tier captures, wing clearance and mesh switches. The private cook already passed the 647-binding regression. |

The user kept the **original MM8 Ogre Warrior** and previously kept the MM6 Cleric. Keep the A8 Ogre and A4 Cleric family rollouts closed. The remaining seven reviewed pilots were installed, bringing this batch to **14 installed bodies**. The [ledger](LEDGER.md) records each decision, install and review link. Use the [orchestrator brief](ORCHESTRATOR.md) for subsequent family rollouts.

Source commit `9163a21c` is in `assets_source`. OpenYAMM commit `a3aaed4948` pins that source revision and contains the corresponding `assets_dev/` models, textures and bindings. The [installed actor regression](checks/approved_20261203/actors.log) passed 647 descriptors on 185 models. The [desktop texture verification](checks/approved_20261203/desktop-textures.log) passed for 21 bodies and props, and the [Xeen generator check](checks/approved_20261203/xeen_world.log) found zero different or stale files.
