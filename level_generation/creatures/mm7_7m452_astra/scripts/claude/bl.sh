#!/bin/bash
# bl.sh <script.py> [args]: Blender headless without a window
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra/work/tmp BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions PYTHONDONTWRITEBYTECODE=1
s=$1; shift
/snap/bin/blender -b --factory-startup -t 4 --python-exit-code 1 -P "$s" -- "$@" 2>&1 | grep -vE '^(Blender|Read|Info|Saved|Fra:|Time|$)|Quit'
exit ${PIPESTATUS[0]}
