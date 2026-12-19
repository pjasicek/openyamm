#!/usr/bin/env bash
set -euo pipefail
p=$(dirname "$(dirname "$(realpath "$0")")")
heavy="$p/../../../tools/heavy.sh"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
"$heavy" 4 g++ -O3 -std=c++20 -shared -fPIC "$p/scripts/pairs.cpp" -o "$p/work/pairs.so"
bash "$p/scripts/produce.sh"
"$heavy" 4 python3 -B "$p/scripts/audit.py"
"$heavy" 4 python3 -B "$p/scripts/retention.py"
bash "$p/scripts/speed.sh"
bash "$p/scripts/gait.sh"
bash "$p/scripts/verify.sh"
"$heavy" 4 python3 -B "$p/scripts/strips.py"
"$heavy" 4 python3 -B "$p/scripts/presentation.py"
"$heavy" 4 python3 -B "$p/scripts/film.py" Attack Standing Walking Walk2 Jog Running Sprint Hit Death Dead Fidget
"$heavy" 4 python3 -B "$p/scripts/media_check.py"
