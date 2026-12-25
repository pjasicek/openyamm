#!/usr/bin/env bash
# uv.sh: the three frozen layouts (work/frozen/geo_{Head,Body,Gear}.npz)
N=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natm_opus; B="bash $N/../opus_wave/heavy3.sh 6 /snap/bin/blender --background --factory-startup --python"
$B $N/scripts/uv.py -- Head > $N/work/logs/uv_Head.log 2>&1 & $B $N/scripts/uv.py -- Body > $N/work/logs/uv_Body.log 2>&1 & $B $N/scripts/uv_gear.py > $N/work/logs/uv_Gear.log 2>&1 & wait
grep -hE "^UV |GEO|Error|normals of" $N/work/logs/uv_*.log | cut -c1-420
