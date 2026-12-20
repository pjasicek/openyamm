#!/usr/bin/env bash
# Offline repaint from the frozen Stage 4 project, including its original transfer caches.
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
root="$(realpath "$p/../../..")"
w="$p/work/s5"
review="$p/review/s5"
far="$p/../lod_repair_claude"
mkdir -p "$w" "$review"
export TMPDIR="$w" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
run_paint() {
    "$root/tools/heavy.sh" 12 python3 -B "$s/$1.py" "${@:2}"
}
run_far() {
    "$root/tools/heavy.sh" 16 env OMP_NUM_THREADS=4 "$far/venv/bin/python" -B "$@"
}
if (( $# == 0 )); then
    set -- relief paint near bake balance publish metrics probe viewer browser game sheets
fi
for step in "$@"; do
    case "$step" in
        relief) bash "$s/rebuild.sh" relief5 ;;
        paint) run_paint complexion5
               run_paint light5 ;;
        grade) run_paint light5 ;;
        near) run_paint pack5 near ;;
        bake|bake1|bake2|bake3)
            level="${step#bake}"
            run_far "$far/scripts/transfer_textures.py" "$w/reduced.glb" M362 "$w/bake" "${level:-1,2,3}" ;;
        balance) run_far "$s/balance5.py" ;;
        publish) run_paint pack5 publish
            "$root/tools/heavy.sh" 6 "$p/../claude_shared/gltf_venv/bin/python" -W ignore \
                "$root/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" \
                "$p/export/mm7_m362_s5.glb" | tee "$review/winding.txt" ;;
        metrics) run_paint metrics5 ;;
        probe)
            mkdir -p "$review/probe"
            "$root/tools/heavy.sh" 4 bwrap --ro-bind / / \
                --ro-bind "$p/export/mm7_m362_s5.glb" "$root/assets_source/worlds/mm7/models/mm7_m362.glb" \
                --bind "$review/probe" "$p/review/wax" python3 -B "$p/review/inputs/wax_probe.py" | tee "$review/wax_probe.txt" ;;
        game) bash "$s/game5.sh" wax "$p/export/mm7_m362_s5.glb" full ;;
        crops) run_far "$s/crops5.py" ;;
        sheets) run_far "$s/crops5.py"
                run_paint sheets5 ;;
        viewer) run_paint viewer5 ;;
        browser) run_paint check_viewer5 ;;
        *) echo "Unknown paint stage $step" >&2; exit 1 ;;
    esac
done
