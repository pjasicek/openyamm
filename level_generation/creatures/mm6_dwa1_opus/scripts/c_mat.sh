#!/usr/bin/env bash
# c_mat.sh: materials and linings of the body again, its paint projected and merged again (then c_paint.sh compose)
P=$(dirname "$(dirname "$(readlink -f "$0")")"); PY="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"; export TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=4 OMP_NUM_THREADS=4
$PY $P/scripts/matcol.py Body && $PY $P/scripts/project.py tunic && $PY $P/scripts/merge.py Body
