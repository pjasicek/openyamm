#!/bin/bash
# The Cradle's fifteen rows: fruit anchors from the built cradle trees (props/kr_trees_claude, species cradle_*),
# the bed's parts in Blender (one Kore heavy slot), then each tree stood on its bed (compose.py merge) and the
# binding block rewritten. Install afterwards with ./install.sh.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
here="$(cd "$(dirname "$0")" && pwd)"
python3 "$here/compose.py" anchors
"$here/../scripts/vp_slot.sh" 16 \
  /snap/bin/blender -b --factory-startup --python "$here/build_cradle.py" 2>&1 | grep -E "EXPORTED|ROWS|Error|Traceback" || true
python3 "$here/compose.py" merge
python3 "$here/binding_rows.py"
