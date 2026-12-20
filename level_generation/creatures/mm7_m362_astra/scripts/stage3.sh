#!/usr/bin/env bash
# The online claim and the two paid requests are separate, one-time operations.
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
c="$(dirname "$p")/claude_shared"
root="$(realpath "$p/../../..")"
# Preserve the Stage 3 studio grade for the accepted offline comparisons.
export M362_STUDIO=1
export TMPDIR="$p/work" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
if (( $# == 0 )); then set -- check swatches ao grade wool detail4 colour_gate plates painted; fi
for step in "$@"; do
    case "$step" in
        layout)
            test ! -e "$p/work/uv.blend"
            test ! -e "$p/creature_3d_progress.json"
            pack_python="$c/sparrow_venv/py/bin/python"
            for part in body head; do
                bash "$s/rebuild.sh" atlas "$part"
                if [[ $part == head ]]; then
                    bash "$s/rebuild.sh" tailor
                    "$root/tools/heavy.sh" 6 python3 -B "$s/density.py"
                    src=cut_head
                    settings=(--fill .674 --sep 10 --seconds 5)
                else
                    src=base_body
                    settings=(--fill .671 --sep 9 --seconds 12)
                fi
                "$root/tools/heavy.sh" 6 "$pack_python" -B "$c/sparrow_pack.py" "$p/work/$src.npz" \
                    "$p/work/packed_$part.npz" --size 4096 --runs 4 "${settings[@]}"
            done
            "$root/tools/heavy.sh" 6 "$pack_python" -B "$s/uv_overlap.py"
            bash "$s/rebuild.sh" freeze
            bash "$s/rebuild.sh" static
            bash "$s/stage3.sh" check
            "$root/tools/heavy.sh" 6 python3 -B "$s/regions.py"
            mv -n "$p/work/mapped.blend" "$p/work/uv.blend"
            "$root/tools/heavy.sh" 6 python3 -B "$s/prepare.py" ;;
        check) bash "$s/rebuild.sh" verify_uv
               "$root/tools/heavy.sh" 6 python3 -B "$s/uv_check.py" ;;
        ao|painted) bash "$s/rebuild.sh" "$step" ;;
        swatches|grade|wool|detail4|colour_gate|plates)
            "$root/tools/heavy.sh" 12 python3 -B "$s/$step.py" ;;
        *) echo "Unknown paint step $step" >&2; exit 1 ;;
    esac
done
