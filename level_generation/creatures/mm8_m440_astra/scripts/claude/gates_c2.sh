#!/usr/bin/env bash
# All checks on export/t (painted; EXPORT=c for the grey one), then the candidate into ready/ and the comparison beside the accepted figures. Results in review/claude/.
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm8_m440_astra; W=$C/opus_wave; O=$P/review/claude/c2; E=$P/export/t; G=$E/mm8_m440.glb; K=$E/mm8_m440_club.glb
mkdir -p "$O/attack"
python3 $W/check_glb.py $G $K > $O/geometry.txt 2>&1
python3 $C/../decorations/mm8_3d/animated/scripts/check_winding.py $G $K > $O/winding.txt 2>&1
python3 $W/motion_trace/scan.py $G > $O/scan.txt 2>&1
python3 $C/claude_shared/gait_gate.py $G --allow side,up,pelvis > $O/sway.txt 2>&1
python3 $C/claude_shared/postprocess/gait_gate.py --world mm8 --model mm8_m440.glb --candidate $G > $O/stride.txt 2>&1
python3 $W/attack_review/energy.py mm8_m440_astra t/mm8_m440.glb t/mm8_m440_club.glb R .955 Attack Club > $O/attack/energy.txt 2>&1
$W/leadf_heavy.sh mm8_m440 6 timeout 600 /snap/bin/blender --background --factory-startup --threads 2 --python $W/see_through.py -- $G LOD0 > $O/see_through.txt 2>&1

for r in "Standing Fidget" "Walking" "Running Jog" "Sprint Hit" "Attack" "Death Dead"; do OMP_NUM_THREADS=2 python3 $P/scripts/claude/gates.py $r > "$P/work/c/g_${r%% *}.txt" & done; wait
sort -u $P/work/c/g_Standing.txt $P/work/c/g_Walking.txt $P/work/c/g_Running.txt $P/work/c/g_Sprint.txt $P/work/c/g_Attack.txt $P/work/c/g_Death.txt > $O/contact.txt   # name the files: a wildcard picked up results of an older run


python3 $P/scripts/claude/folds.py > $O/folds.txt 2>&1
python3 $P/scripts/claude/under_cloth.py > $O/under_cloth.txt 2>&1
python3 $P/scripts/claude/stretch.py > $O/shoulder_stretch.txt 2>&1
python3 $P/scripts/claude/speed.py > $O/speed.txt 2>&1
python3 $P/scripts/claude/swingfacts.py > $O/swing.txt 2>&1
python3 $P/scripts/claude/gap.py > $O/skirt_gap.txt 2>&1
python3 $P/scripts/claude/clear.py > $O/cloth_distance.txt 2>&1
python3 $P/scripts/claude/rim.py > $O/helmet_rim.txt 2>&1
python3 $P/scripts/claude/corpse.py > $O/corpse_height.txt 2>&1
for k in mm8_m440 mm8_m440_club; do python3 $C/claude_shared/texture_quality.py $E/$k.glb; done > $O/texture_quality.txt 2>&1
python3 $P/scripts/paint/seams.py > $O/seams.txt 2>&1
python3 $P/scripts/paint/normal_sign.py > $O/normal_sign.txt 2>&1
