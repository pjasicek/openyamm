#!/usr/bin/env bash
# Lane B3 (T2R prep): dragon follow-up after the three default layouts: a second head layout with looser small-chart
# merges (fragments 4.7 % on the default), the before shots (they clashed with the layout runs' lease lock).
# AO is baked once the head layout is chosen (b3_ao.sh).
set -uo pipefail
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
bash "$S/b3_uv.sh" "dragon:texpass_head.json:uv_head2:max_stretch=1.5,retry_stretch=2.0"
bash "$S/b3_before_shots.sh" dragon
