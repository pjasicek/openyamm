#!/usr/bin/env bash
set -euo pipefail
S=$(dirname "$0")
D=$(dirname "$S")/review/stopB2
python3 "$S/project.py" | tee "$D/projection.txt"
bash "$S/relief.sh" reduce
