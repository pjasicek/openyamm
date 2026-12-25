#!/usr/bin/env bash
export PYTHONDONTWRITEBYTECODE=1
# plain GLB and the shared checks: clip seconds, both gait gates, check_glb, see_through on every clip, head turn. Heavy part through any.sh by itself. checks.sh [glb]
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m460_opus; C=$P/..; S=$P/scripts; V=$C/claude_shared/gltf_venv/bin/python; G=${1:-$P/export/mm8_m460_plain.glb}; mkdir -p $P/export
[[ $G == *_plain.glb ]] && { $V $S/export_plain.py "$G" | tail -1; $V $S/verify_glb.py "$G"; }
$V $C/claude_shared/gait_gate.py "$G"; echo "gait_gate exit $?"
B=$P/work/tmp/actors_rows.yml; A=$C/../../assets_dev/worlds/mm8/models/actors.yml; python3 -B $S/bind.py $A $B || cp $A $B      # after the install the rows are the new ones already
$V -B $S/gait_rows.py $B "$G" 2>&1 | tail -16; echo "installed gait gate exit ${PIPESTATUS[0]}"
$V $C/opus_wave/check_glb.py "$G"; sleep 15; GB=6 bash $S/any.sh bash $S/glb_checks.sh "$G"
