#!/bin/bash
# Run structure scripts in Blender: tools/blend.sh models/a.py [models/b.py ...]
# Each builds a few hundred faces in a second or two. Kore's rule: every Blender job holds one of Kore's heavy
# slots, so call this through tools/build_structures.sh (one slot for the whole batch).
set -euo pipefail
cd "$(dirname "$0")/.."
for m in "$@"; do
  /snap/bin/blender --background --factory-startup --python "$m" 2>&1 | grep -E "^wrote|^EXPORTED|Error|error|Traceback|line [0-9]" || true
done
