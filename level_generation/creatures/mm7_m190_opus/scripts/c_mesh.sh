# c_mesh.sh [all] (all = parts, mail, head, high too): game mesh again and all that hangs on it, clips as they are: low, rig, mail shares, gate, stretch, armpits, clay, see-through; logs/fz.log, fzm.log, see.log
D=$(dirname $0); source $D/env.sh
[ "$1" ] && bash $D/c_fz.sh "$( [ $1 = all ] || echo $1 )" || TAIL=60 B low.py | grep "LOW\|lids\|hem\|unfold\|rror\|line\|GRIP low round 5" > $P/work/logs/fz.log 2>&1
{ B rig_mesh.py | grep "RIG\|rror\|line"; cd $P; OPENBLAS_NUM_THREADS=4 python3 $D/mail_weights.py; bash $D/c_gate.sh nogen; python3 scripts/stretch.py; ../claude_shared/gltf_venv/bin/python -W ignore scripts/export_clay.py; } > $P/work/logs/fzm.log 2>&1
bash $D/c_arm.sh & TAIL=80 B see_through.py $P/work/clay.glb > $P/work/logs/see.log; wait
