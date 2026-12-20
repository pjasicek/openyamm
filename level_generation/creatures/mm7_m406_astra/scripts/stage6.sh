#!/bin/bash
# Refit on the signed-off 5b animation. The private game capture is a separate review step.
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
r=$(realpath "$p/../../..")
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$p/work"
run() { "$r/tools/heavy.sh" 6 python3 "$s/$1.py" "${@:2}"; }
mkdir -p "$p/work/s6" "$p/review/s6"
g++ -std=c++20 -O3 -march=native -shared -fPIC "$s/strain6.cpp" -o "$p/work/s6/strain.so"
for name in shoulder6 fit6 export6 audit6 pictures6; do run "$name"; done
for gate in traces motion arm grip gait; do bash "$s/check6.sh" "$gate"; done
for gate in look reduced; do bash "$s/gates.sh" "$gate" stage6; done
run seams6
bash "$s/step.sh" packed6
candidate="$p/work/s6/shoulders.glb"
target="$p/export/mm7_m406_astra.glb"
if ! cmp -s "$candidate" "$target"; then
    cmp "$p/work/s5b/attack.glb" "$target"
    cp "$candidate" "$target"
fi
bash "$s/step.sh" reimport s6
bash "$s/review_viewer.sh" s6
run receipt5b s6
