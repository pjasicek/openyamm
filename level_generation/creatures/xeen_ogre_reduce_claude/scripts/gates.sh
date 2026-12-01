#!/usr/bin/env bash
# The creature project's gates (its gates.sh list: wrist swing, G5 hand stretch, G6 contacts, soles, jerk; script copies)
# on a gate blend (gate_blend.py: the project's rig_v6 master with the Body faces of a GLB). Logs in work/gates/<label>/.
# Usage: gates.sh <gate blend> <label> "<actions>"
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
B=$1; L=$2; A=$3; mkdir -p "$here/work/gates/$L"
for s in g5_hand_stretch.py g6_contacts.py sole_probe.py gate_wrist.py jerk_probe.py; do
  log="$here/work/gates/$L/${s%.py}.log"
  flock "$here/../xeen_orc_reduce_claude/work/blender.lock" "$here/scripts/cap.sh" /snap/bin/blender --background --factory-startup --disable-autoexec --threads 4 \
    --python-exit-code 1 --python "$here/scripts/$s" -- "$B" $A > "$log" 2>&1 || echo "FAILED $s"
  echo "=== $s"; grep -E '^[A-Z][A-Z0-9_]+[ :]' "$log" | grep -v -E '^(Blender|FBX|Read|Info|INFO|Warning|WARNING)' | cut -c1-300
  [ -f "$here/work/g6_contacts.json" ] && [ $s = g6_contacts.py ] && cp "$here/work/g6_contacts.json" "$here/work/gates/$L/"
done
