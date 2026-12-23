# mail only: mail, high (heads of the last run), low, rig, solved shares, stretch, armpit pictures
D=$(dirname $0); source $D/env.sh; { B mail.py | grep "MAIL\|rror\|line"; TAIL=60 B head.py | grep "rror\|line"; B high.py | grep "HIGH\|rror"; TAIL=60 B low.py | grep "LOW\|lids\|rror"; B rig_mesh.py | grep "RIG\|rror"; cd $P; OPENBLAS_NUM_THREADS=3 python3 scripts/mail_weights.py; python3 scripts/stretch.py; } > $P/work/logs/shape.log 2>&1
bash $D/c_arm.sh
