#!/usr/bin/env bash
set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
cd "$p"
python3 scripts/best_hands.py
python3 scripts/scapula.py
python3 scripts/mid_mips.py
python3 scripts/proof_skin.py
bash scripts/verify_selected.sh
python3 scripts/summary.py
python3 scripts/report.py
