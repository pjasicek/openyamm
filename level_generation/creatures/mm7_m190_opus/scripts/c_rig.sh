# c_rig.sh: like c_mesh.sh, without building the game mesh again
D=$(dirname $0); source $D/env.sh
{ B rig_mesh.py | grep "RIG\|rror\|line"; cd $P; OPENBLAS_NUM_THREADS=4 python3 $D/mail_weights.py; bash $D/c_gate.sh nogen; python3 scripts/stretch.py; ../claude_shared/gltf_venv/bin/python -W ignore scripts/export_clay.py; } > $P/work/logs/fzm.log 2>&1
bash $D/c_arm.sh & TAIL=80 B see_through.py $P/work/clay.glb > $P/work/logs/see.log; wait
