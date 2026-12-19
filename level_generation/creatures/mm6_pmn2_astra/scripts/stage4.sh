#!/usr/bin/env bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
root="$(realpath "$p/../../..")"
w="$p/work/s4"
far="$p/../lod_repair_claude"
export TMPDIR="$w" ASTRA3A=1 PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
mkdir -p "$w" "$p/export" "$p/review/s4" "$p/review/lods"
run_far() {
    "$root/tools/heavy.sh" 16 "$far/venv/bin/python" -B "$@"
}
run_check() {
    "$root/tools/heavy.sh" 12 python3 -B "$s/$1.py"
}
if (( $# == 0 )); then set -- build bake publish audit check gait viewer distance browser; fi
for step in "$@"; do
    case "$step" in
        build) run_check export4 ;;
        bake)
            run_far "$s/reduce4.py"
            for node in Mage Staff; do
                sizes=2:512,3:256
                if [[ $node == Staff ]]; then sizes=2:256,3:128; fi
                run_far "$far/scripts/unwrap_lods.py" "$w/${node}_lods.glb" "$node" "$w/$node/bake" "$sizes"
                run_far "$far/scripts/transfer_textures.py" "$w/${node}_lods.glb" "$node" "$w/$node/bake"
            done ;;
        publish)
            run_far "$s/balance4.py"
            for node in Mage Staff; do
                dest="$p/export/mm6_pmn2_astra.glb"
                if [[ $node == Staff ]]; then dest="$w/Staff_review.glb"; fi
                run_far "$far/scripts/apply_bake.py" "$w/${node}_lods.glb" "$node" "$w/$node/balanced" "$dest" 2,3
                if [[ $node == Mage ]]; then run_far "$far/scripts/verify_far_only.py" "$w/${node}_lods.glb" "$dest"; fi
                if [[ $node == Staff ]]; then
                    cmp "$dest" "$p/export/mm6_pmn2_staff_astra.glb"
                    dest="$p/export/mm6_pmn2_staff_astra.glb"
                fi
                "$p/../claude_shared/gltf_venv/bin/python" -W ignore \
                    "$root/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" \
                    "$dest" | tee "$p/review/s4/winding_$node.txt"
            done ;;
        audit)
            export LOD_RENDER_CULL=1
            "$root/tools/heavy.sh" 16 bash "$far/scripts/audit.sh" "$w/audit" \
                "$p/export/mm6_pmn2_astra.glb" "$p/export/mm6_pmn2_staff_astra.glb"
            run_far "$s/audit4.py" ;;
        gait) run_check gait4 | tee "$p/review/s4/gait.txt" ;;
        check)
            run_check gate4
            bash "$s/rebuild.sh" reimport4 ;;
        distance)
            bash "$s/rebuild.sh" distance4
            run_check sheets4 ;;
        viewer) run_check viewer4 ;;
        browser) run_check check_viewer4 ;;
        surfaces)
            # Reproduce the Stage 4 baseline and Stage 5 comparison entirely under this project.
            compare="$p/work/s5"
            mkdir -p "$compare/test/worlds/mm6/models" "$p/review/s5"
            cp "$p/export/mm6_pmn2_astra.glb" "$compare/test/worlds/mm6/models/mm6_pmn2.glb"
            for pair in base:before test:cooked; do
                "$root/tools/heavy.sh" 12 python3 -B "$root/tools/cook_models.py" --profile desktop \
                    --source "$compare/${pair%:*}" --output "$compare/${pair#*:}" --only worlds/mm6/models/mm6_pmn2.glb
            done
            run_check verify5
            run_check meter5
            "$root/tools/heavy.sh" 12 python3 -B "$s/meter5.py" maps
            bash "$s/rebuild.sh" distance4 surfaces
            run_check sheets5 ;;
        *) echo "Unknown stage $step" >&2; exit 1 ;;
    esac
done
