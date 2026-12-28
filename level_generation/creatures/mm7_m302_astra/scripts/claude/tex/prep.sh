#!/usr/bin/env bash
# prep.sh: accepted grey mesh -> detailed mesh, frozen parts, new UVs of body and head (the club keeps its UVs, bakes and paint), bakes and the renders to paint over
set -e; T=$(dirname "$(realpath "$0")"); S=$(realpath $T/..); P=$(realpath $S/../..); X=$P/work/tex; O=$P/work/tmp/stopb_state; export OPENBLAS_NUM_THREADS=4
python3 -B $S/high.py | tail -3
python3 -B $T/freeze.py
cp $O/moved/frozen_b1/geo_Club.npz $X/frozen/geo_Club.npz
python3 - "$X/frozen/rig.npz" "$O/moved/frozen_b1/rig.npz" <<'PY'
import sys, numpy as np
a, b = (np.load(x)['parts'].tolist() for x in sys.argv[1:]); assert a == b, (set(a) ^ set(b)); print('same parts')
PY
bash $T/steps.sh "high.py"
LIMIT=3000 TH=8 bash $T/steps.sh "uv.py Body | uv.py Head"
cp $X/geo_Body.npz $X/geo_Head.npz $X/frozen/
bash $T/bake_all.sh
