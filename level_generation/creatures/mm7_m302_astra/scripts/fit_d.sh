set -eu
S=$(dirname "$0")
R=$(dirname "$S")/review/stop_b
/snap/bin/blender -b --factory-startup -t 5 --python-exit-code 1 -P "$S/shape.py" > "$R/refit.txt"
python3 -B "$S/rebind.py"
python3 -B "$S/drape.py"
/snap/bin/blender -b --factory-startup -t 5 --python-exit-code 1 -P "$S/contact.py" -- > "$R/refit_contact.txt"
grep -E '(^touch|keys$|beard)' "$R/refit_contact.txt"
