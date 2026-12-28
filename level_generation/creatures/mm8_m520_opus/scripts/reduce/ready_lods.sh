#!/usr/bin/env bash
# ready_lods.sh: puts the body and the rock with their far levels and shadows into export/ (built on the LOD0 that `paint.sh glb` writes) and refreshes ready/ (ready.sh). Installs nothing.
set -euo pipefail; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m520_opus; W=$P/work/reduce
cp --remove-destination $W/mm8_m520.glb $P/export/mm8_m520.glb; cp --remove-destination $W/rock.glb $P/export/mm8_m520_boulder.glb; bash $P/scripts/ready.sh
