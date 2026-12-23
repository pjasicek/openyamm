#!/bin/bash
# gates.sh: the shared gates on the clay model (LOD0, rig, clips, part colours); outputs in review/stop_a
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m312_opus/work/tmp OMP_NUM_THREADS=3
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; D=$C/mm7_m312_opus; O=$D/review/stop_a; G=$D/work/clay.glb
python3 $D/scripts/clay_glb.py; python3 $C/opus_wave/check_glb.py $G > $O/check_glb.txt 2>&1
python3 $C/claude_shared/postprocess/gait_gate.py --world mm7 --model mm7_m312.glb --candidate $G --set walking=Walking --set run=Jog --set stride_length=1.0 --set run_stride_length=1.40 > $O/gait_gate.txt 2>&1 &
$C/opus_wave/heavy3.sh 6 /snap/bin/blender --background --factory-startup -P $C/claude_shared/look_check.py -- $D/work/clay_look.glb $O/look_check.png --turns "0,0;45,0;-45,0;45,25;-45,25;45,-25;-45,-25;0,25" > $O/look_check.txt 2>&1 &
i=0; for s in "Standing Walking Jog Hit" "Death Dead Talk" "Attack Fidget" "Fidget2 Fidget3"; do i=$((i+1)); $C/opus_wave/heavy3.sh 6 /snap/bin/blender --background --factory-startup -P $C/opus_wave/see_through.py -- $G $s > $D/work/see_$i.txt 2>&1 & done
wait; cat $D/work/see_[1-4].txt | grep -v "^Blender\|^$" > $O/see_through.txt; echo GATESDONE
