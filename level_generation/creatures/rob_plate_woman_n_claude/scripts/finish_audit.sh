#!/bin/bash
# Continue from the accepted F5 exports in work/audit/pre, three distinct bodies.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
cd "$(dirname "$(realpath "$0")")/.."
o=work/audit
g=$(realpath ../claude_shared/gltf_venv/bin/python)
for t in a b c; do
    f=rob_plate_woman
    if [[ $t != a ]]; then f=rob_plate_woman_$t; fi
    p=$o/$f
    python3 scripts/wrist_weights.py "$o/pre/$f.glb" "$p.weights.glb"
    python3 scripts/fit_audit.py "$p.weights.glb" "$p.fit.glb" "$t"
    if [[ $t == b ]]; then
        python3 ../rise_of_baa/scripts/wrist_patch.py "$p.fit.glb" "$p.final.glb" plate
    else
        python3 scripts/skirt_clear.py "$p.fit.glb" "$p.final.glb" "$t"
    fi
    python3 ../../decorations/mm8_3d/animated/scripts/check_winding.py "$p.final.glb"
    python3 scripts/grip_names.py "$p.final.glb" "$p.final.grip.glb" --to-grip
    "$g" ../rise_of_baa/scripts/grip_audit_gate.py "$p.final.grip.glb" --side R \
        --prop "export/${f}_sword.glb" --node Sword --json "$p.final.json" > "$p.final.gate"
    grep GRIPAUDIT "$p.final.gate"
    sha256sum "$p.final.glb"
done
