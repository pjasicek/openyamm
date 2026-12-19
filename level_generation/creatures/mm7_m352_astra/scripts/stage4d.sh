#!/usr/bin/env bash
# Replay only the brow alternatives, with the archived 4c mesh and maps.
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
root="$(realpath "$p/../../..")"
far="$p/../lod_repair_claude"
export TMPDIR="$p/work" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
run_far() {
    "$root/tools/heavy.sh" 12 "$far/venv/bin/python" -B "$@"
}
if (( $# == 0 )); then set -- paint build check sheets; fi
for step in "$@"; do
    case "$step" in
        paint) "$root/tools/heavy.sh" 12 python3 -B "$s/brows4d.py" ;;
        build)
            run_far "$s/lod4d.py"
            for version in A B; do
                path="$p/work/s4d/$version"
                run_far "$far/scripts/apply_bake.py" "$path/source.glb" M352 "$path" "$path/candidate.glb" 1,2,3
            done ;;
        check) run_far "$s/check4d.py" ;;
        sheets) "$root/tools/heavy.sh" 12 python3 -B "$s/plates.py" 4d A B game comparison ;;
        *) echo "Unknown stage $step" >&2; exit 1 ;;
    esac
done
