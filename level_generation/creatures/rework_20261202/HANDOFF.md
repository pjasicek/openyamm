# Creature rework handoff · December 3

[Recent and earlier viewers](index.html) · [Per-model ledger](LEDGER.md) · [Orchestrator brief](ORCHESTRATOR.md)

The batch has 19 installed reworked bodies, including the paired Wyverns. The user kept the original MM6 Cleric, MM6 Harpy, MM7 Goblin and MM8 Ogre Warrior families.

The user kept the original MM6 New Sorpigal villager for all three dress colours. The remake is archived. [Decision and comparison](../mm6_pfem_mm9_codex/README.md)

| Recent creature | Decision and evidence |
|---|---|
| MM6 Bat | Installed the corrected one-second fall. The old trial jerked at about 0.33 s, and its viewer looped Death. The corrected viewer holds the final pose. Keep the matching `mm6_bat.cook.yml` alongside the source to preserve the two-sided wings. [Previous vs. corrected fall](../mm6_bat_rework_codex/review/death_revision/death-comparison.mp4) · [Install parity](../mm6_bat_rework_codex/review/installed/parity.json) |
| MM6 Harpy | Restored the original Harpy, Harpy Hag and Harpy Witch with their animations and all 33 textures. [Originals in game](../mm6_hrp_rework_codex/review/original-restored/tiers.png) · [Verification](../mm6_hrp_rework_codex/review/original-restored/verification.json) |
| MM6 Spider | Installed the three native tiers. The walk clears the left forelegs. They still cross briefly in Run and Sprint. [Gameplay](../mm6_spi1_rework_codex/review/game/comparison.mp4) · [Receipt](../mm6_spi1_rework_codex/review/installed/install.json) |
| MM7 Devil | Installed the reviewed gait and attack. Some walking foot slide and distant eye blending remain. [Installed tiers](../mm7_m178_rework_codex/review/installed/three-tiers.jpg) · [Receipt](../mm7_m178_rework_codex/review/installed/signoff.json) |
| MM8 Lizardman Warrior | Installed the reviewed body and three tiers with the existing sword. The Death thumb snap and armour intersections are documented. [Installed tiers](../mm8_m404_rework_codex/review/installed/installed-tiers.jpg) · [Receipt](../mm8_m404_rework_codex/review/installed/verification.json) |
| MM7 Goblin Fighter | Kept the original Goblin, Hobgoblin and Goblin Lord, their broadsword and bindings. [Original files verified](../mm7_m246_rework_codex/review/original-preserved.json) |
| MM7 veiled townswoman | Earlier approved-family rollout installed in MM7 and Xeen. [Jog at game speed](../mm7_m372_rework_codex/review/revision1/jog_bound.mp4) · [Receipt](../mm7_m372_rework_codex/review/installed/verification.json) |

The next independent pilot is the [paired MM7 Roc and MM8 Thunderbird](../mm7_m390_rework_codex/BRIEF.md). Its brief is queued and both models still need leases before starting. Keep the MM8 lightning cast and the 875 ms native talon strike.

The previous 14-body checkpoint used source commit `9163a21c` and runtime commit `a3aaed4948`. Those commits predate the six subsequent installations. [Previous checkpoint regression](checks/approved_20261203/actors.log) · [Evening installed regression](checks/approved_evening_20261203/actors.log)
