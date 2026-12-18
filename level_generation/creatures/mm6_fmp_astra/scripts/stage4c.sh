#!/usr/bin/env bash
set -euo pipefail
s=$(dirname "$(realpath "$0")")
root=$(realpath "$s/../../../..")
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 FMP_S4C=1
if (( $# == 0 )); then set -- master contact build reduce publish check pictures viewer; fi
for part in "$@"; do
    case "$part" in
        master)
            python3 "$s/jaw.py"
            "$root/tools/heavy.sh" 12 python3 "$s/colour.py"
            bash "$s/rebuild.sh" materials s4c
            python3 "$s/perspective.py"
            "$root/tools/heavy.sh" 12 python3 "$s/dye.py" s4c ;;
        contact)
            python3 "$s/look.py" s4c
            bash "$s/rebuild.sh" contact actual full s4c ;;
        build|reduce) bash "$s/stage4.sh" "$part" ;;
        publish)
            python3 "$s/order.py" lod0 near reduced
            python3 "$s/compare4c.py" base
            bash "$s/stage4.sh" publish ;;
        check)
            python3 "$s/compare4c.py"
            bash "$s/stage4.sh" check ;;
        pictures)
            keys=(user pfem pman gua)
            for name in pfem fmp pman; do
                for d in 1 1.5; do
                    for a in 0 -25 25; do keys+=("near_${name}_${d}_$a"); done
                done
            done
            bash "$s/rebuild.sh" lit "${keys[@]}" {clay_,}head_{06..10} eye_2_{0,27,-90,90,180} {a,b,c}_{front,turn,side,back}
            python3 "$s/sheets.py" ;;
        viewer)
            "$root/tools/heavy.sh" 12 python3 "$s/viewer.py"
            "$root/tools/heavy.sh" 12 python3 "$s/check_review.py" ;;
        *) echo "Unknown S4c step $part" >&2; exit 1 ;;
    esac
done
