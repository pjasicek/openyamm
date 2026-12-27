#!/bin/bash
# one full round after a change of shape (npz files) or clips: rig, clips, cloth, joints, contacts, gate. round.sh [gate|nogate]
S=$(dirname "$(realpath "$0")"); PY=$S/../../claude_shared/gltf_venv/bin/python; cd "$S" || exit 1; L=$S/../work/logs
$PY rig_base.py > $L/r_rig.log 2>&1 || { tail -5 $L/r_rig.log; exit 1; }; $PY clips.py > $L/r_clips.log 2>&1 || { tail -5 $L/r_clips.log; exit 1; }
timeout 200 $PY sim.py > $L/r_sim.log 2>&1 || { tail -5 $L/r_sim.log; exit 1; }; timeout 300 $PY ssdr.py > $L/r_ssdr.log 2>&1 || { tail -5 $L/r_ssdr.log; exit 1; }; timeout 300 $PY fixup.py 26 || exit 1
[[ $1 == nogate ]] || timeout 300 $PY gate.py
