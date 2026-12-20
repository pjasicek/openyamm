#!/usr/bin/env bash
# Offline only. Layout steps are disabled once the upload UVs are locked.
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
c="$(dirname "$p")"
root="$(realpath "$c/../..")"
export TMPDIR="$p/work" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
py() {
    "$root/tools/heavy.sh" 12 python3 -B "$s/$1.py"
}
pack() {
    "$root/tools/heavy.sh" 6 "$c/claude_shared/sparrow_venv/py/bin/python" -B "$@"
}
for step in "$@"; do
    case "$step" in
        body|head)
            test ! -e "$p/work/uv.blend"
            bash "$s/rebuild.sh" atlas "$step"
            bash "$s/rebuild.sh" tailor "$step"
            if [[ "$step" == head ]]; then
                py density
                settings=(--fill .664 --sep 13 --seconds 9)
            else
                settings=(--fill .666 --sep 9 --seconds 16)
            fi
            pack "$c/claude_shared/sparrow_pack.py" "$p/work/cut_$step.npz" "$p/work/packed_$step.npz" \
                --size 4096 --runs 4 "${settings[@]}" ;;
        gate)
            test ! -e "$p/work/uv.blend"
            pack "$s/uv_overlap.py"
            bash "$s/rebuild.sh" freeze
            bash "$s/rebuild.sh" static
            py uv_check
            bash "$s/rebuild.sh" verify_uv ;;
        lock) py prepare ;;
        returns|ramps|grade|body_paint|colour_gate|plates|swatches) py "$step" ;;
        ao|paint_master|light_test) bash "$s/rebuild.sh" "$step" ;;
        verify) bash "$s/rebuild.sh" verify_uv paint ;;
        *) echo "Unknown paint step $step" >&2; exit 1 ;;
    esac
done
