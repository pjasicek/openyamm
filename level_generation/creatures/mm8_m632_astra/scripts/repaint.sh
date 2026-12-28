#!/bin/bash
set -eu
p=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra
s=$p/scripts
bash "$s/run.sh" python3 "$s/export.py"
bash "$s/bake.sh"
bash "$s/run.sh" bash "$s/compose.sh" color pack
