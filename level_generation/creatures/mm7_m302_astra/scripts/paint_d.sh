set -eu
S=$(dirname "$0")
P=$(dirname "$S")
R=$P/review/stop_b
export OMP_NUM_THREADS=5
for step in palettes compose transfer finish rows drape wax_probe space; do
    case "$step" in
        compose) log=paint ;;
        finish) log=package ;;
        space) log=spaceD ;;
        wax_probe) log=wax ;;
        *) log=$step ;;
    esac
    python3 -B "$S/$step.py" > "$R/$log.txt"
done
python3 -B "$S/texture_quality.py" "$P/export/mm7_m302.glb" --json "$R/quality.json" > "$R/quality.txt"
python3 -B "$S/compare_d.py" > "$R/compare_d.txt"
