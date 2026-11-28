#!/bin/bash
# Run model scripts in Blender (each a second or two, well under 1 GB: run directly, not in a heavy slot).
#   tools/blend.sh models/a.py [models/b.py ...]
set -uo pipefail
cd "$(dirname "$0")/.."
for m in "$@"; do
  blender --background --factory-startup --python-exit-code 1 --python "$m" 2>&1 \
    | grep -E "^wrote|tiles|partial|  .*hh_|Error|error|Traceback|line [0-9]" || true
done
