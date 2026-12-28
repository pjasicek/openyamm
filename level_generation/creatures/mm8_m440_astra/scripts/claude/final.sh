#!/usr/bin/env bash
# All checks on export/t (painted; EXPORT=c for the grey one), then the candidate into ready/ and the comparison beside the accepted figures. Results in review/claude/.
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm8_m440_astra; W=$C/opus_wave; O=$P/review/claude; E=$P/export/${EXPORT:-t}; G=$E/mm8_m440.glb; K=$E/mm8_m440_club.glb
mkdir -p "$O/attack"
python3 $W/check_glb.py $G $K > $O/geometry.txt 2>&1
python3 $C/../decorations/mm8_3d/animated/scripts/check_winding.py $G $K > $O/winding.txt 2>&1
python3 $W/motion_trace/scan.py $G > $O/scan.txt 2>&1
python3 $C/claude_shared/gait_gate.py $G --allow side,up,pelvis > $O/sway.txt 2>&1
python3 $C/claude_shared/postprocess/gait_gate.py --world mm8 --model mm8_m440.glb --candidate $G > $O/stride.txt 2>&1
python3 $W/attack_review/energy.py mm8_m440_astra ${EXPORT:-t}/mm8_m440.glb ${EXPORT:-t}/mm8_m440_club.glb R .955 Attack Club > $O/attack/energy.txt 2>&1
$W/leadf_heavy.sh mm8_m440 6 timeout 600 /snap/bin/blender --background --factory-startup --threads 2 --python $W/see_through.py -- $G LOD0 > $O/see_through.txt 2>&1
cp $G $P/ready/mm8_m440.glb; cp $K $P/ready/mm8_m440_club_astra.glb
for r in "Standing Fidget" "Walking" "Running Jog" "Sprint Hit" "Attack" "Death Dead"; do OMP_NUM_THREADS=2 python3 $P/scripts/claude/gates.py $r > "$P/work/c/g_${r%% *}.txt" & done; wait
sort -u $P/work/c/g_Standing.txt $P/work/c/g_Walking.txt $P/work/c/g_Running.txt $P/work/c/g_Sprint.txt $P/work/c/g_Attack.txt $P/work/c/g_Death.txt > $O/contact.txt   # name the files: a wildcard picked up results of an older run
bash $W/compare_viewer.sh mm8_m440 | tail -1
python3 $P/scripts/claude/sums.py          # ready/sha256.txt always matches the files beside it
