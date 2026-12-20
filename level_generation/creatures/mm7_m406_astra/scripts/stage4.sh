#!/usr/bin/env bash
# The lighting runs are separate. They need a unique run name and the desktop game.
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
r=$(realpath "$p/../../..")
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
job() {
    "$r/tools/heavy.sh" 8 python3 -B "$s/$1.py" "${@:2}"
}
g++ -std=c++20 -O3 -shared -fPIC "$s/pairs.cpp" -o "$p/work/pairs.so"
bash "$s/step.sh" hem4
job check4
job finish4
bash "$s/base4.sh" > "$p/work/base4.log" 2>&1
job cut4 close
job cut4
job maps4
job means4 build
job sweep4
job runtime4
job sheets4 compare
job sheets4
bash "$s/validate4.sh"
