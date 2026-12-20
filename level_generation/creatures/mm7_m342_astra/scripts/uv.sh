#!/usr/bin/env bash
# Local use only. The default rechecks the saved UVs and regenerates the head request.
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
shared="$(dirname "$p")/claude_shared"
run="$(realpath "$p/../../../tools/heavy.sh")"
w="$p/work"
sp="$shared/sparrow_venv/py/bin/python"
export TMPDIR="$w" OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
if [[ $# == 0 ]]; then set -- check prepare; fi
for step in "$@"; do
    case "$step" in
        clay) "$run" 4 python3 -B "$s/close2c.py" ;;
        unwrap)
            bash "$s/rebuild.sh" atlas head
            bash "$s/rebuild.sh" tailor head
            "$run" 4 "$sp" -B "$shared/sparrow_pack.py" "$w/cut_head.npz" "$w/packed_head.npz" --size 4096 ;;
        freeze)
            "$run" 4 "$sp" -B "$s/uv_overlap.py"
            bash "$s/rebuild.sh" freeze ;;
        check)
            bash "$s/rebuild.sh" verify_uv
            bash "$s/rebuild.sh" static
            "$run" 4 "$shared/gltf_venv/bin/python" -B "$s/uv_check.py"
            "$run" 4 python3 -B "$s/regions.py"
            "$run" 4 python3 -B "$s/uv_review.py" ;;
        prepare) "$run" 4 python3 -B "$s/prepare.py" ;;
        *) echo "Unknown step $step" >&2; exit 1 ;;
    esac
done
