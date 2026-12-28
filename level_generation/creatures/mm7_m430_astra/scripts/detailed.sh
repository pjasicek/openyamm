set -eu
S="$(dirname "$0")"
P="$(dirname "$S")"
export PYTHONDONTWRITEBYTECODE=1
python3 "$S/sculpt.py" > "$P/review/stopB/sculpt4.txt"
cat "$P/review/stopB/sculpt4.txt"
/snap/bin/blender -b --factory-startup -t 6 --python-exit-code 1 -P "$S/detail_scene.py" > "$P/work/sculpt.log"
python3 "$S/detail_sheet.py"
