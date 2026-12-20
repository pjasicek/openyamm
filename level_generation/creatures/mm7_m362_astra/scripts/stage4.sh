#!/usr/bin/env bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
root="$(realpath "$p/../../..")"
w="$p/work/s4"
far="$p/../lod_repair_claude"
export TMPDIR="$w" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
mkdir -p "$w" "$p/review/lods" "$p/review/s4" "$p/export"
run_far() {
    "$root/tools/heavy.sh" 16 "$far/venv/bin/python" -B "$@"
}
run_check() {
    "$root/tools/heavy.sh" 9 python3 -B "$s/$1.py" "${@:2}"
}
if (( $# == 0 )); then
    set -- paint build reduce bake balance publish rolls parity audit switches gait viewer browser
fi
for step in "$@"; do
    case "$step" in
        paint) for f in grade wool detail4; do
                   "$root/tools/heavy.sh" 12 python3 -B "$s/$f.py"
               done ;;
        build) run_check finish4
               run_check ramps
               run_check export4 ;;
        probe) run_check probe4 ;;
        unwrap) run_far "$s/unwrap4.py" ;;
        geometry) run_far "$s/reduce4.py" ;;
        reduce) run_far "$s/reduce4.py"
                run_far "$s/unwrap4.py" ;;
        bake|bake1|bake2|bake3)
            level="${step#bake}"
            run_far "$far/scripts/transfer_textures.py" "$w/reduced.glb" M362 "$w/bake" "${level:-1,2,3}" ;;
        audit) run_check gate4 ;;
        balance) run_far "$s/balance4.py" ;;
        publish) run_far "$far/scripts/apply_bake.py" "$w/reduced.glb" M362 "$w/balanced" "$p/export/mm7_m362_astra.glb" 1,2,3
            "$p/../claude_shared/gltf_venv/bin/python" -W ignore \
                "$root/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" \
                "$p/export/mm7_m362_astra.glb" | tee "$p/review/s4/winding.txt" ;;
        parity) bash "$s/rebuild.sh" reimport4
                bash "$s/rebuild.sh" contact reimport 1 ;;
        switches)
            target="$w/switch"
            mkdir -p "$target"
            python3 -B -I "$far/scripts/lod_split.py" "$target" "$p/export/mm7_m362_astra.glb"
            LOD_RENDER_CULL=1 "$root/tools/heavy.sh" 16 timeout -k 15s 10m /snap/bin/blender \
                --background --factory-startup --threads 4 --python-exit-code 1 \
                --python "$far/scripts/lod_render.py" -- "$target" mm7_m362_astra > "$target/render.log" 2>&1
            if grep 'LODRENDER fail' "$target/render.log"; then exit 1; fi
            python3 -B -I "$far/scripts/lod_score.py" "$target" | tee "$p/review/lods/scores.tsv"
            test "$(wc -l < "$p/review/lods/scores.tsv")" -eq 4 ;;
        gait) "$root/tools/heavy.sh" 6 python3 -B "$p/../claude_shared/postprocess/gait_gate.py" --world mm7 \
                --model mm7_m362.glb --candidate "$p/export/mm7_m362_astra.glb" --set stride_length=1.33 \
                --set run_stride_length=1.9433333 | tee "$p/review/s4/gait.txt" ;;
        rolls) run_check rolls4 ;;
        sheets) run_check sheets4 ;;
        viewer) run_check viewer4 ;;
        browser) run_check check_viewer4 ;;
        *) echo "Unknown stage $step" >&2; exit 1 ;;
    esac
done
