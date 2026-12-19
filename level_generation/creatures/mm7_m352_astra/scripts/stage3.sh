#!/usr/bin/env bash
# Offline replay from the signed-off UVs and the two archived jobs.
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
root="$(realpath "$p/../../..")"
export TMPDIR="$p/work" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
if (( $# == 0 )); then set -- swatches ao grade detail4 wool colour_gate plates; fi
for step in "$@"; do
    case "$step" in
        ao) bash "$s/rebuild.sh" ao ;;
        plates4c) "$root/tools/heavy.sh" 12 python3 -B "$s/plates.py" game heads comparison lineups close ;;
        swatches|grade|detail4|wool|colour_gate|plates) "$root/tools/heavy.sh" 12 python3 -B "$s/$step.py" ;;
        *) echo "Unknown paint step $step" >&2; exit 1 ;;
    esac
done
