#!/usr/bin/env bash
# gates_final.sh [run stride m]: every gate that reads work/body.glb -> review/panel2_fixed/gates/*.txt (see-through runs in Blender through bl.sh).
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm8_m628_opus; V=$C/claude_shared/gltf_venv/bin/python; O=$P/review/panel2_fixed/gates; G=$P/work/body.glb; mkdir -p $O; export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
$V $P/scripts/glb_grey.py > /dev/null
$V $C/claude_shared/gait_gate.py $G > $O/gait_gate.txt 2>&1 &
$V $C/claude_shared/postprocess/gait_gate.py --world mm8 --model mm8_m628.glb --candidate $G --set walking=Walk --set run=Run --set stride_length=1.36 --set run_stride_length=${1:-2.55} > $O/gait_gate_game.txt 2>&1 &
$V $C/opus_wave/motion_trace/scan.py $G > $O/motion_scan.txt 2>&1 &
{ for c in Standing Walk Run Attack Hit Death Fidget; do $V $C/opus_wave/motion_trace/robe_wobble.py $G $c 2>/dev/null | grep robe; done; } > $O/skirt_wobble.txt &       # one clip per call: the tool stops at a clip without this cloth
$V $P/scripts/energy.py > $O/energy.txt 2>&1 &
wait
for f in gait_gate gait_gate_game motion_scan skirt_wobble; do echo "== $f"; tail -n 24 $O/$f.txt | cut -c1-260; done; tail -1 $O/energy.txt
