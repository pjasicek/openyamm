set -eu
S=$(dirname "$0")
R=$(dirname "$S")/review/stop_b
blender_check() {
    /snap/bin/blender -b --factory-startup -t 5 --python-exit-code 1 -P "$S/$1.py" -- "${@:2}"
}
blender_check shape > "$R/refit.txt"
python3 -B "$S/rebind.py"
python3 -B "$S/review.py" hands
python3 -B "$S/draw.py" preview
blender_check contact > "$R/refit_contact.txt"
if grep -E '^(beard coat|upper coat|cap coat|[RL]hand beard|[RL]hand club)' "$R/refit_contact.txt"; then
    exit 1
fi
if [ "${1:-}" = head ]; then bash "$S/unwrap.sh" refreeze_head; fi
