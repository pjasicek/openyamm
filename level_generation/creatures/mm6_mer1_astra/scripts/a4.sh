set -eu
S="$(dirname "$0")"
bash "$S/form.sh" > "$S/../work/tmp/form.log"
python3 "$S/export.py"
python3 "$S/detail_view.py"
python3 "$S/a4.py"
python3 "$S/probe.py" > "$S/../review/stopB/probe.txt"
