#!/usr/bin/env bash
# One review_render.py run through the model-remake heavy slot (cap 8, 4 threads).
# Usage: [VIEWS=front,tq RES=520x640] render.sh <body glb> <out prefix> <skin> <hood 0|1> clip:frame[,frame] ...
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; repo="$(cd -- "$here/../../.." && pwd)"
log="$here/work/render_$(basename "$2").log"
"$repo/output/xeen_model_remake/heavyslot.sh" 8 /snap/bin/blender --background --factory-startup --disable-autoexec --threads 4 \
  --python-exit-code 1 --python "$here/scripts/review_render.py" -- "$@" > "$log" 2>&1 || { tail -20 "$log"; exit 1; }
grep "^REVIEW" "$log"
