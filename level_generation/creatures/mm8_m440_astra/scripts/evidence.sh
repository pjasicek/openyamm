#!/usr/bin/env bash
set -eu
S="$(dirname "$0")"
O="$(dirname "$S")/review/stopB2"
python3 "$S/verify.py" > "$O/verification.txt"
python3 "$S/evidence.py"
python3 "$S/settling.py" > "$O/settling.txt"
python3 "$S/wrists.py"
bash "$S/more.sh"
