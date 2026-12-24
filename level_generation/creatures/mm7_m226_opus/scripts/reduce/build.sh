#!/usr/bin/env bash
# build.sh <tag> [sword LODs, default the installed ones]: far levels from work/reduce/set_<tag>.json (no such file = far_budget.json or the old tables) -> work/reduce/cand/<tag>/*.glb. The export stays.
set -uo pipefail; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m226_opus; W=$P/work/reduce; t=$1; O=$W/cand/$t; mkdir -p "$O" "$W/tmp"; export TMPDIR=$W/tmp OPENBLAS_NUM_THREADS=6 LODW=$W/build_$t LODOUT=$O; [[ -f $W/set_$t.json ]] && export LODSET=$W/set_$t.json
"$P/../lod_repair_claude/venv/bin/python" -W ignore -B "$P/scripts/lod.py" "$P/work/lod0.glb" "$O/mm7_m226.glb" > "$W/build_$t.log" 2>&1; echo "body exit $?"; grep "Error\|middle\|WROTE" "$W/build_$t.log" | cut -c1-500
"$P/../claude_shared/gltf_venv/bin/python" -W ignore -B "$P/scripts/sword_glb.py" ${2:-280,160,110} | tail -5
