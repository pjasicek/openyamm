#!/bin/bash
# Run model scripts in Blender: tools/blend.sh models/a.py [models/b.py ...]
# Each script builds a few hundred faces in a second or two (well under 1 GB), so it runs directly, not in a heavy slot.
set -euo pipefail
cd "$(dirname "$0")/.."
for m in "$@"; do
  blender --background --factory-startup --python "$m" 2>&1 | grep -E "^wrote|Error|error|Traceback|line [0-9]" || true
done
