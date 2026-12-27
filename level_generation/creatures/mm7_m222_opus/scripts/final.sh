#!/usr/bin/env bash
# The whole closing check of the clay on one state: clips, gates, head turn, export, gait gates, GLB check, see-through and look check (Blender), pictures. Logs in work/logs/, summary printed.
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm7_m222_opus; V=$C/claude_shared/gltf_venv/bin/python; L=$P/work/logs; G=$P/work/clay.glb; N=$P/work/tmp/clay_ns.glb
export OMP_NUM_THREADS=2 TMPDIR=$P/work/tmp; B="/snap/bin/blender --background --factory-startup -t 6"
[ "$1" = keep ] || { bash $P/scripts/clips.sh > $L/clips.txt 2>&1; echo "clips $?"; }
bash $P/scripts/gates.sh > $L/gates.txt 2>&1 & $V $P/scripts/look.py > $L/look.txt 2>&1 & W=$!; $V $P/scripts/export_clay.py > $L/export.txt 2>&1; echo "export $?"; $V $P/scripts/export_clay.py $N --no-sword >> $L/export.txt 2>&1; echo "export without sword $?"; wait $W; echo "look $?"; wait
$V $C/claude_shared/gait_gate.py $G > $L/gait.txt 2>&1; echo "gait_gate $?"
$V $C/claude_shared/postprocess/gait_gate.py --world mm7 --model mm7_m222.glb --candidate $G --set walking=Walking --set run=Running --set sprint=Sprint > $L/gait_game.txt 2>&1; echo "gait_gate in game scale $?"
$V $C/opus_wave/check_glb.py $G > $L/check_glb.txt 2>&1; echo "check_glb $?"
$V $P/scripts/stop_a.py > $L/pictures.txt 2>&1; echo "pictures $?"
bash $C/opus_wave/heavy3.sh 4 $B --python $C/opus_wave/see_through.py -- $N > $L/see_through.txt 2>&1; echo "see_through $?"
bash $C/opus_wave/heavy3.sh 4 $B --python $C/claude_shared/look_check.py -- $G $P/review/a_look.png --size 420 > $L/look_check.txt 2>&1; echo "look_check $?"
cat $L/gates.txt; grep "FAIL\|closest" $L/look.txt; grep "^SEE Soldier" $L/see_through.txt
