set -eu
S="$(dirname "$0")"
P="$(dirname "$S")"
B="$P/review/stopB"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
python3 "$S/donors.py" > "$P/work/donors.log"
python3 "$S/export.py"
python3 "$S/tools.py"
python3 "$S/roots.py" > "$B/roots.txt"
python3 "$S/anchors.py" > "$B/anchors.txt"
python3 "$S/wrists.py" > "$B/wrists.txt"
python3 "$S/nape.py" > "$B/nape.txt"
python3 "$S/nape_detail.py" > "$B/nape_detail.txt"
python3 "$S/a3.py" > "$B/a3.txt" &
a=$!
bash "$S/review.sh" &
b=$!
python3 "$S/contacts.py" > "$B/contacts.txt"
python3 "$S/contacts.py" look > "$B/turns.txt"
wait "$a"
echo Contacts
python3 "$S/coverage.py" 0 1 2 3 > "$B/coverage.txt" &
a=$!
bash "$S/finish.sh"
wait "$b"
wait "$a"
bash "$S/blender_checks.sh"
bash "$S/detailed.sh"
