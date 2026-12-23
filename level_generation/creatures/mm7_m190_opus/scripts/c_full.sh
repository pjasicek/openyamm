# model -> low -> rig -> clips -> gate (and strips)
D=$(dirname $0); source $D/env.sh; B mail.py; B head.py >/dev/null; B high.py; B low.py | grep "GRIP\|LOW\|rror"; B rig_mesh.py | grep "RIG\|rror"; OPENBLAS_NUM_THREADS=4 python3 $D/mail_weights.py; bash $D/c_gate.sh
