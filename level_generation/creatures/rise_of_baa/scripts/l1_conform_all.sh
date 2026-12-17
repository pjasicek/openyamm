#!/bin/bash
# Lane L1, 2026-12-10: re-run every conform after the fill change (push-pull pyramid for wide gaps); all start from
# raw/preconform/ (and the Cerberus grade from raw/pregrade/), so the results are repeatable.
set -u
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
bash $S/l1_conform_r.sh | cut -c1-150
bash $S/l1_conform_v.sh | cut -c1-150
python3 $S/l1_cerberus_fix.py > /dev/null
echo "cerberus redone"
