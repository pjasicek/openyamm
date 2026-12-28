#!/usr/bin/env bash
# All checks on export/t (painted; EXPORT=c for the grey one), then the candidate into ready/ and the comparison beside the accepted figures. Results in review/claude/.
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm8_m440_astra; W=$C/opus_wave; O=$P/review/claude/e; E=$P/export/t; G=$E/mm8_m440.glb; K=$E/mm8_m440_club.glb
mkdir -p "$O/attack"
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
echo DONE
