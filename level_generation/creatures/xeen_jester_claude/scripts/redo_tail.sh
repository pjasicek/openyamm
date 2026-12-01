#!/usr/bin/env bash
# Replay from clip_timing to the installed GLB (after a timing fix): clip_timing -> elbow_clear (Attack:L) ->
# juggle_balls -> gates -> build_runtime -> LOD2/3 repair -> finish --install. Usage: TOK=<lease> scripts/redo_tail.sh
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; repo="$(cd -- "$here/../../.." && pwd)"
W=$here/work; S=$here/scripts
$S/step.sh clip_timing.py $W/rig_v4.blend $W/rig_v5t.blend
EASE=6 $S/step.sh elbow_clear.py $W/rig_v5t.blend $W/rig_v5c.blend $W/measure_ref.blend Attack:L:forearm
$S/step.sh juggle_balls.py $W/rig_v5c.blend $W/rig_v5.blend
$S/gates.sh > $here/logs/gates_v5b.log 2>&1
$S/build_runtime.sh
cd $here/lodrepair; rm -rf work export
LOD_REPAIR_PYTHON=$repo/level_generation/creatures/lod_repair_claude/venv/bin/python $repo/output/xeen_model_remake/heavyslot.sh 16 \
  python3 scripts/repair.py --source ../export/xeen_jester_merged.glb xeen_jester_merged > ../logs/lodrepair.log 2>&1
tail -1 ../logs/lodrepair.log
$S/finish.sh --install
