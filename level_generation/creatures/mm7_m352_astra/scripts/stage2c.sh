#!/usr/bin/env bash
# Local only. No account, workspace claim, network request or installation.
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(realpath "$s/..")"
c="$(dirname "$p")"
root="$(realpath "$c/../..")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 TMPDIR="$p/work"
py() {
    "$root/tools/heavy.sh" 6 python3 -B "$@"
}
for stage in "$@"; do
    case "$stage" in
        plates) bash "$s/rebuild.sh" thumb
                py "$s/close.py"
                py "$s/silhouette.py" ;;
        body|head)
            bash "$s/rebuild.sh" atlas "$stage"
            bash "$s/rebuild.sh" tailor "$stage"
            if [[ "$stage" == head ]]; then
                py "$s/density.py"
                settings=(--fill .677 --sep 12 --seconds 6)
            else
                settings=(--fill .665 --sep 9 --seconds 13)
            fi
            "$root/tools/heavy.sh" 6 "$c/claude_shared/sparrow_venv/py/bin/python" -B "$c/claude_shared/sparrow_pack.py" \
                "$p/work/cut_$stage.npz" "$p/work/packed_$stage.npz" --size 4096 --runs 4 "${settings[@]}" ;;
        export) "$root/tools/heavy.sh" 6 "$c/claude_shared/sparrow_venv/py/bin/python" -B "$s/uv_overlap.py"
                bash "$s/rebuild.sh" freeze
                bash "$s/rebuild.sh" static
                py "$s/uv_check.py" ;;
        check) bash "$s/rebuild.sh" verify_uv ;;
        masks) py "$s/regions.py"
               py "$s/uv_review.py" ;;
        prepare) test -f "$p/review/uv_rig.json"
                 test -f "$p/review/body_quality.json"
                 test -f "$p/review/head_quality.json"
                 if [[ ! -e "$p/work/uv.blend" ]]; then
                     mv "$p/work/mapped.blend" "$p/work/uv.blend"
                 fi
                 py "$s/prepare.py" ;;
        *) exit 2 ;;
    esac
done
