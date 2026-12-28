#!/usr/bin/env bash
# All checks on export/t (painted; EXPORT=c for the grey one), then the candidate into ready/ and the comparison beside the accepted figures. Results in review/claude/.
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm8_m440_astra; W=$C/opus_wave; O=$P/review/claude/e; E=$P/export/t; G=$E/mm8_m440.glb; K=$E/mm8_m440_club.glb
mkdir -p "$O/attack"
python3 $W/check_glb.py $G $K > $O/geometry.txt 2>&1
python3 $C/../decorations/mm8_3d/animated/scripts/check_winding.py $G $K > $O/winding.txt 2>&1
python3 $W/motion_trace/scan.py $G > $O/scan.txt 2>&1
python3 $C/claude_shared/gait_gate.py $G --allow side,up,pelvis > $O/sway.txt 2>&1
python3 $C/claude_shared/postprocess/gait_gate.py --world mm8 --model mm8_m440.glb --candidate $G > $O/stride.txt 2>&1
python3 $W/attack_review/energy.py mm8_m440_astra t/mm8_m440.glb t/mm8_m440_club.glb R .955 Attack Club > $O/attack/energy.txt 2>&1
$W/leadf_heavy.sh mm8_m440 6 timeout 600 /snap/bin/blender --background --factory-startup --threads 2 --python $W/see_through.py -- $G LOD0 > $O/see_through.txt 2>&1



for k in mm8_m440 mm8_m440_club; do python3 $C/claude_shared/texture_quality.py $E/$k.glb; done > $O/texture_quality.txt 2>&1
python3 $P/scripts/paint/seams.py > $O/seams.txt 2>&1
python3 $P/scripts/paint/normal_sign.py > $O/normal_sign.txt 2>&1
echo DONE
