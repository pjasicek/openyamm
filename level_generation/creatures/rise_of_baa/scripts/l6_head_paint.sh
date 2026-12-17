#!/usr/bin/env bash
# Lane L6: one tier's 1K head maps from its head retexture (or a stand-in folder): l6_compose_head.py (4K -> 1K,
# normal, metal/rough with the head AO, grade, neck seam gain), l6_head_regions.py (mask by the body's region rules),
# l6_head_touch.py (an optional paint touch from scripts/head_touch.json), l6_finalize_head.py (gutter fill). The finals textures/<prefix>_<t>_final_* switch l6_build.sh's head step on.
# Usage: l6_head_paint.sh <family> <tier> [meshy job dir rel. to the project, default meshy/retexture_head_<t>_v1]
#        [prefix, default rob_head]
set -euo pipefail
f=$1; t=$2; job=${3:-meshy/retexture_head_${t}_v1}; prefix=${4:-rob_head}
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
python3 "$S/l6_compose_head.py" "$f" "$t" "$job" --prefix "$prefix" | tail -1 | cut -c1-600
python3 "$S/l6_head_regions.py" "$f" "$t" --prefix "$prefix" | tail -4
python3 "$S/l6_head_touch.py" "$f" "$t" --prefix "$prefix" | tail -4
python3 "$S/l6_finalize_head.py" "$f" --prefix "$prefix" "$t" | tail -1
