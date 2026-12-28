#!/usr/bin/env bash
# Keep the three final reductions and UV maps. Update the animation source only.
set -euo pipefail
S=$(dirname "$0")
P=$(dirname "$S")
D=$P/review/stopB2
python3 "$S/motion.py"
bash "$S/candidate.sh" pack settle
cat "$D/settle.txt"
bash "$S/candidate.sh" allframes
