#!/bin/bash
# all quick gates of STOP A on export/clay.glb -> work/logs/gates/*.txt (run through nothing heavy; see_through.sh is its own job)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m612_opus; C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; O=$C/opus_wave; G=${1:-$P/export/clay.glb}; L=$P/work/logs/gates; mkdir -p $L
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
N=$(basename $G)
python3 $O/check_glb.py $G > $L/check.txt 2>&1 &
python3 $C/claude_shared/gait_gate.py $G > $L/gait.txt 2>&1 &
python3 $O/motion_trace/scan.py $G > $L/scan.txt 2>&1 &
python3 $O/motion_trace/toe_drag.py $G Walking:1.832 Walk2:1.3858 Running:1.832 > $L/toe.txt 2>&1 &
python3 $O/attack_review/energy.py mm8_m612_opus $N claw.glb R ${HIT:-0.7333} Attack B_R_Hand > $L/energy_attack.txt 2>&1 &
python3 $O/attack_review/energy.py mm8_m612_opus $N claw.glb R ${REL:-0.8} Cast B_R_Hand > $L/energy_cast.txt 2>&1 &
wait
