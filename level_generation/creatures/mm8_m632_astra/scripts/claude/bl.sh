#!/bin/bash
# bl.sh <cap GB> <script in scripts/claude/> [args]: headless Blender through lead E's lane, at most 4 threads
set -uo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra; G=$1; S=$2; shift 2
exec bash $P/../opus_wave/lane_e.sh server $G env TMPDIR=$P/work/tmp PYTHONDONTWRITEBYTECODE=1 BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python $P/scripts/claude/$S -- "$@"
