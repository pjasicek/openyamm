#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
scripts/check_motion.sh
python3 scripts/metrics.py
python3 scripts/bindings.py
python3 scripts/contacts.py
python3 scripts/head_bob.py
python3 scripts/walk_floor_trace.py > review/walk_review2/floor.json
python3 scripts/verify.py
python3 ../../decorations/mm8_3d/animated/scripts/check_winding.py export/mm7_m302{,_club}.glb > review/winding.txt
