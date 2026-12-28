#!/usr/bin/env bash
set -eu
S="$(dirname "$0")"
P="$(dirname "$S")"
python3 "$S/candidate.py" > "$P/review/stopB2/cook.txt"
python3 "$S/private.py" day old_day old_dark dark fight rest old_rest
python3 "$S/played.py"
bash "$S/boundary.sh"
