#!/bin/bash
# Lane L1, 2026-12-10: clean stale fit records of every batch-2 R tier and rebuild their gate sheets.
set -u
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
for spec in servant:.:xm1094 devotee:.:xm1019 crusader:.:xm1063 recruit:.:xm1059 recruit:tier_b:xm1058 \
    recruit:tier_c:xm1060 crossbowman:.:xm1004 crossbowman:tier_b:xm1005 crossbowman:tier_c:xm1006 \
    swordsman:.:xm1061 swordsman:tier_b:xm1062 brute_goblin:.:xm1073 brute_goblin:tier_b:xm1074; do
    IFS=: read -r fam sub set <<< "$spec"
    echo "== $fam $sub"
    python3 $S/l1_clean_fit_records.py "$fam" "$sub" "$set"
done
echo "== prophet ."
python3 $S/l1_clean_fit_records.py prophet . xm1021 --v-from 0.16
