#!/usr/bin/env bash
# gait.sh: gait gate on work/clay.glb (walk, run, sprint)
export TMPDIR=$(dirname "$(dirname "$(readlink -f "$0")")")/work/tmp; C=$(dirname "$(dirname "$(dirname "$(readlink -f "$0")")")"); P=$C/mm8_lizardman_peasant_opus
$C/claude_shared/gltf_venv/bin/python $C/claude_shared/postprocess/gait_gate.py --world mm8 --model mm8_lizardman_peasant.glb --candidate ${1:-$P/work/clay.glb} "${@:2}"
