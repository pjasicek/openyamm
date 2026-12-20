#!/usr/bin/env bash
# Offline texture pass. Keep the lead's installed source and original probe results untouched.
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
root="$(realpath "$p/../../..")"
far="$p/../lod_repair_claude"
w="$p/work/s5"
review="$p/review"
out="$review/s5"
export TMPDIR="$w" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3
mkdir -p "$w/bake" "$out"
run_far() {
    "$root/tools/heavy.sh" 12 "$far/venv/bin/python" -B "$@"
}
if (( $# == 0 )); then
    set -- relief paint bake balance publish crops viewer browser game
fi
for step in "$@"; do
    case "$step" in
        relief) bash "$s/rebuild.sh" relief5 ;;
        paint) "$root/tools/heavy.sh" 10 python3 -B "$s/wax5.py"
               python3 -B "$s/pack5.py" ;;
        bake) run_far "$far/scripts/transfer_textures.py" "$w/reduced.glb" M342 "$w/bake" 1,2,3 ;;
        balance) run_far "$s/balance4.py" --s5 ;;
        publish)
            "$root/tools/heavy.sh" 9 python3 -B "$s/pack5.py" publish
            # The probe has hard-coded paths. Bind the candidate only inside this process.
            "$root/tools/heavy.sh" 4 bwrap --ro-bind / / \
                --ro-bind "$p/export/mm7_m342.glb" "$root/assets_source/worlds/mm7/models/mm7_m342.glb" \
                --bind "$out" "$review/wax" python3 -B "$review/inputs/wax_probe.py" | tee "$out/wax_probe.txt" ;;
        crops) run_far "$s/crops5.py" final ;;
        viewer) "$root/tools/heavy.sh" 9 python3 -B "$s/viewer4.py" s5 ;;
        browser) "$root/tools/heavy.sh" 9 python3 -B "$s/check_viewer4.py" s5 ;;
        game)
            bash "$s/test_candidate.sh" wax
            mv "$review/s4/"{luma_wax.txt,brightness_wax.json,nine_wax.png} "$out/"
            python3 -B "$s/compare5.py" ;;
        *) echo "Unknown step $step" >&2; exit 1 ;;
    esac
done
