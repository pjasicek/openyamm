# model of the freeze round on the rig: c_fzrig.sh [noshape]  shape, rig, mail shares, clips, gate, stretch, belt; logs/fzrig.log
D=$(dirname $0); source $D/env.sh; [ "$1" ] || bash $D/c_fz.sh
{ B rig_mesh.py | grep "RIG\|rror\|line"; cd $P; OPENBLAS_NUM_THREADS=4 python3 $D/mail_weights.py; bash $D/c_gate.sh; python3 scripts/stretch.py; python3 scripts/beltview.py Running Sprint; ../claude_shared/gltf_venv/bin/python work/tmp/corpse.py; } > $P/work/logs/fzrig.log 2>&1
