#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export TMPDIR="$PWD/work/tmp" OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
py=../claude_shared/sparrow_venv/py/bin/python
"$py" scripts/atlas_layout.py
"$py" ../claude_shared/sparrow_pack.py work/layout.npz work/packed180.npz --rotation 180 --sep 6 --fill .61 --seconds 12 --runs 5
