# weights only: rig, then how far the clips of the last round pull the edges
D=$(dirname $0); source $D/env.sh; cd $P; B rig_mesh.py | grep "RIG\|rror\|line"; OPENBLAS_NUM_THREADS=4 python3 scripts/mail_weights.py; python3 scripts/stretch.py
