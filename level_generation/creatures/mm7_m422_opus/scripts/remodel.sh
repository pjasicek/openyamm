#!/usr/bin/env bash
# remodel.sh <step.py> ...: named modelling steps in order (parts.py high.py low.py), then rig, clips and gate
S=$(dirname "$(realpath "$0")"); V=$S/../../claude_shared/gltf_venv/bin/python
[[ $# -gt 0 ]] && { HERE=1 GB=8 TH=6 bash $S/any.sh bash $S/steps.sh "$@" 2>&1 | tail -4 | cut -c1-900; }
$V $S/rig_mesh.py | tail -1 | cut -c1-120; bash $S/clips.sh > $S/../work/logs/clips.log; grep "clear\|FAIL\|lift" $S/../work/logs/clips.log | cut -c1-240; bash $S/gate.sh
