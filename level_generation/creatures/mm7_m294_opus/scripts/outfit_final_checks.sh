#!/usr/bin/env bash
# outfit_final_checks.sh <glb>: gait gates and look limits of the final outfit; logs work/outfit/final/gates/, picture review/checks/head_turn_final.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m294_opus; C=$P/..; G=$1; L=$P/work/outfit/final/gates; V=$C/claude_shared/gltf_venv/bin/python; export TMPDIR=$P/work/tmp; mkdir -p $L
{ $V $C/claude_shared/postprocess/gait_gate.py --world mm7 --model mm7_m294.glb --candidate $G --set walking=Walking --set run=Jog --set stride_length=1.5361 --set run_stride_length=2.5944; echo "exit $?"; $V $C/claude_shared/gait_gate.py $G; echo "exit $?"; } > $L/gait.log 2>&1
python3 -B - $G $P/work/tmp/look.glb <<'Y'
import json, struct, sys
b = open(sys.argv[1], 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; j = b[20:20 + n].replace(b'Necromancer_LOD', b'Necromancer_FAR'); open(sys.argv[2], 'wb').write(b[:20] + j + b[20 + n:])
Y
$C/opus_wave/heavy3.sh 8 /snap/bin/blender --background --factory-startup --threads 4 --python $C/claude_shared/look_check.py -- $P/work/tmp/look.glb $P/review/checks/head_turn_final.png --turns "0,0;60,0;-60,0;60,-20;-60,20;0,30;0,-30;45,-30" > $L/look.log 2>&1
tail -12 $L/gait.log | cut -c1-200; grep -v "^$" $L/look.log | tail -14 | cut -c1-200
