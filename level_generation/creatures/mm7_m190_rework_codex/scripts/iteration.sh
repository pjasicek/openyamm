#!/usr/bin/env bash
set -euo pipefail
p=$(cd "$(dirname "$0")/.." && pwd)
python3 -u "$p/scripts/motion.py" > "$p/work/motion.log"
"$p/scripts/measure.sh"
python3 -u "$p/scripts/contacts.py" > "$p/work/contacts.log"
python3 -u "$p/../mm9_dwarf_claude/scripts/arm_hand_gate.py" "$p/export/mm7_m190.glb" "$p/review/metrics/arms.json" --side L=_L_ --side R=_R_ --outer-only --exact > "$p/work/arms.log"
python3 "$p/scripts/skirt.py"
