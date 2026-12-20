#!/usr/bin/env bash
set -euo pipefail
s=$(dirname "$(realpath "$0")")
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
if [[ $1 == movies ]]; then
    python3 "$s/reels.py" video
    bash "$s/encode.sh"
else
    python3 "$s/reels.py" stills strips
fi
