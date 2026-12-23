# mesh round with the clips as they are: shape, rig, mail shares, gate, stretch; logs/fzm.log
D=$(dirname $0); source $D/env.sh; bash $D/c_fz.sh; { B rig_mesh.py | grep "RIG\|rror\|line"; cd $P; OPENBLAS_NUM_THREADS=4 python3 $D/mail_weights.py; bash $D/c_gate.sh nogen; python3 scripts/stretch.py; } > $P/work/logs/fzm.log 2>&1
