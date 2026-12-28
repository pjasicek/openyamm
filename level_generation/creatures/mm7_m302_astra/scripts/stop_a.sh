#!/usr/bin/env bash
set -eu
S=$(dirname "$0")
P=$(dirname "$S")
if [ -z "${LANE_E:-}" ]; then
    mkdir -p "$P/work/tmp" "$P/work/film" "$P/export" "$P/review/stop_a"
    exec bash "$P/../opus_wave/lane_e.sh" server 4 env TMPDIR="$P/work/tmp" OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 bash "$0" "$@"
fi
if [ "${1:-}" = shape ]; then
    bash "$S/hands.sh"
fi
bash "$S/recheck.sh" "$@"
bash "$S/pictures.sh"
bash "$S/gates.sh"
