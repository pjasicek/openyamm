#!/bin/bash
# Proxy GLB, then the gait gate and the motion trace over every clip.
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm8_m628_opus; V=$C/claude_shared/gltf_venv/bin/python
$V $P/scripts/glb.py | tail -1; $V $C/claude_shared/gait_gate.py $P/work/proxy.glb; $V $C/opus_wave/motion_trace/scan.py $P/work/proxy.glb
