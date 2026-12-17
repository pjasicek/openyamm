#!/usr/bin/env bash
# F4 shoulder removal. A single slot covers all serial Blender, mesh and gate
# commands. The gates compare the verified pre-F4 version against the new GLB.
set -euo pipefail
p=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_blooddrinker_claude
repo=/home/pjasicek/github/OpenYAMM
if [[ ${F4_BD_SLOT:-0} != 1 ]]; then
    exec "$p/../rise_of_baa/scripts/heavyslot.sh" 16 env F4_BD_SLOT=1 OPENBLAS_NUM_THREADS=1 \
        OMP_NUM_THREADS=1 bash "$0"
fi
: "${CREATURE_TOKEN:?expected project lease}"
old=$p/export/pre_f4/rob_blooddrinker.glb
echo "2d40c1245f026416032549a710b4ca1e73d254bb7a4848883ba0d818a8af0030  $old" | sha256sum -c
bash "$p/scripts/run_checks_bd.sh" pre_f4 > "$p/work/checks_pre_f4.log" 2>&1
grep 'WING GATE PASS' "$p/work/checks_pre_f4.log"
bash "$p/scripts/build_runtime_bd.sh" v1 2>&1 | tee "$p/work/runtime_f4_resume.log"
bash "$p/scripts/run_checks_bd.sh" f4 > "$p/work/checks_f4.log" 2>&1
grep 'WING GATE PASS' "$p/work/checks_f4.log"
python3 "$p/scripts/gates_diff.py" "$p/review/gates/run_pre_f4/gates.json" "$p/review/gates/run_f4/gates.json" \
    | tee "$p/work/f4_gates_diff.log"
python3 "$p/../rise_of_baa/scripts/clips_unchanged.py" "$old" "$p/export/rob_blooddrinker.glb" \
    > "$p/work/f4_clip_check.txt" || grep -Fxq '  mesh geometry or weights differ' "$p/work/f4_clip_check.txt"
cat "$p/work/f4_clip_check.txt"
sha256sum "$p/export/rob_blooddrinker.glb"
