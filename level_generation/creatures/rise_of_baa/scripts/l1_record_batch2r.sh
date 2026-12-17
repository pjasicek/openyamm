#!/bin/bash
# Lane L1, 2026-12-10: record the batch-2 R selections (sha256) in each project's creature_3d_progress.json.
set -eu
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
R=$C/rise_of_baa/scripts/l1_record_masters.py
N="R masters, edits of the base masters; outline gate outline_fit.py (raw IoU >= 0.95 kept unresampled, else one uniform fit, outline_fit.json); RGB under alpha 0 zeroed"
python3 $R $C/rob_servant_claude tier_a=. --note gate="$N"
python3 $R $C/rob_devotee_claude tier_a=. --note gate="$N"
python3 $R $C/rob_prophet_claude tier_a=. --note gate="$N; fitted and measured below the head band (v 0.16): crown removed, halo attachment"
python3 $R $C/rob_recruit_claude tier_a=. tier_b=tier_b tier_c=tier_c --note gate="$N"
python3 $R $C/rob_crossbowman_claude tier_a=. tier_b=tier_b tier_c=tier_c --note gate="$N"
python3 $R $C/rob_swordsman_claude tier_a=. tier_b=tier_b --note gate="$N"
python3 $R $C/rob_crusader_claude tier_a=. --note gate="$N"
python3 $R $C/rob_brute_goblin_claude tier_a=. tier_b=tier_b --note gate="$N"
