#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
S="$(dirname "$(realpath "$0")")"
P="$(dirname "$S")"
R="$(realpath "$P/../../..")"
mkdir -p "$P/work" "$P/review"
python3 -B "$S/study.py"
TMPDIR="$P/work" g++ -std=c++20 -O3 -fPIC -shared "$P/../mm6_pfem_astra/scripts/clay.cpp" -o "$P/work/clay.so"
"$R/tools/heavy.sh" 16 "$R/tools/run_creature_blender.sh" level_generation/creatures/mm7_m322_astra/scripts/stage1.py solve
python3 -B "$S/grip.py"
"$R/tools/heavy.sh" 16 "$R/tools/run_creature_blender.sh" level_generation/creatures/mm7_m322_astra/scripts/verify.py
python3 -B "$S/compare.py"
python3 -B "$S/features.py"
python3 -B "$S/details.py"
python3 -B "$S/gate.py"
cp "$P/work/m322_astra.blend" "$P/work/model.blend"
