#!/bin/bash
# Every gate on export/: gates.sh -> work/logs/gates.txt. Strides are those of clips.py.
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm7_m270_opus; G=$P/export/mm7_m270.glb; L=$P/work/logs; PY=$C/claude_shared/gltf_venv/bin/python; W=${W:-1.24}; J=${J:-1.56}
export OMP_NUM_THREADS=2
python3 $C/claude_shared/postprocess/gait_gate.py --world mm7 --model mm7_m270.glb --candidate $G --set walking=Walking --set run=Jog --set stride_length=$W --set run_stride_length=$J > $L/gait_play.txt 2>&1 &
python3 $C/claude_shared/gait_gate.py $G > $L/gait_head.txt 2>&1 &
python3 $P/scripts/mt/scan.py $G > $L/scan.txt 2>&1 &
python3 $P/scripts/mt/toe_drag.py $G Walking:$W Jog:$J > $L/toe.txt 2>&1 &
python3 $P/scripts/mt/robe_wobble.py $G Standing Walking Jog Attack Hit Fidget Death > $L/wobble.txt 2>&1 &
$C/claude_shared/gltf_venv/bin/python $P/scripts/mt/energy.py mm7_m270_opus mm7_m270.glb mm7_m270_staff_opus.glb L .633 Attack Staff > $L/energy.txt 2>&1 &
python3 $P/scripts/gate.py Standing Walking Jog Attack Hit Fidget Death > $L/inside.txt 2>&1 &
$C/opus_wave/wave_heavy.sh g 6 /snap/bin/blender -b --factory-startup -t 2 -P $C/opus_wave/see_through.py -- $G > $L/see.txt 2>&1 &
wait
for f in gait_play gait_head scan toe wobble inside; do echo "=== $f"; cut -c1-420 $L/$f.txt; done; echo "=== see"; grep -v "^Blender\|^$" $L/see.txt | tail -40 | cut -c1-300
