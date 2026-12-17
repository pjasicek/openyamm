#!/usr/bin/env bash
# run_gates on the installed Succubus v7 (assets_source copy, read only) into review/gates_v7_baseline/, the baseline
# for the 2026-12-12 staff fist fix (the v7 rows were overwritten by the v8 checks).
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM; S=$repo/level_generation/creatures/rob_succubus_claude
export HEAVYSLOT_PRIO=1
mkdir -p $S/review/gates_v7_baseline
$repo/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh 6 bash \
  $repo/level_generation/creatures/claude_shared/gates/run_gates.sh $repo/assets_source/engine/models/rob_succubus.glb \
  --config $S/gates.json --out $S/review/gates_v7_baseline > $S/work/gates_v7_baseline.log 2>&1
echo "run_gates exit $?"
python3 -c "import json,sys;d=json.load(open(sys.argv[1]));print(d['counts'],[a['path'] for a in d['assets']])" \
  $S/review/gates_v7_baseline/gates.json
