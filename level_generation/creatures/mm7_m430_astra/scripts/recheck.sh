set -eu
S="$(dirname "$0")"
P="$(dirname "$S")"
B="$P/review/stopB"
export PYTHONDONTWRITEBYTECODE=1
python3 "$S/export.py"
python3 "$S/tools.py"
python3 "$S/roots.py" > "$B/roots.txt"
python3 "$S/anchors.py" > "$B/anchors.txt"
python3 "$S/contacts.py" > "$B/contacts.txt"
python3 "$S/contacts.py" look > "$B/turns.txt"
echo Contacts
python3 "$P/work/probes/check_glb.py" "$P/export/mm7_m430.glb" "$P/export/mm7_m430_dagger_astra.glb" > "$B/check.txt"
