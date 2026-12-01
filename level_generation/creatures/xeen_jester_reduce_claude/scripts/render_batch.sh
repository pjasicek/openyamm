#!/usr/bin/env bash
# render_batch.py through the model-remake heavy slot (cap 8, 4 threads). Usage: render_batch.sh <jobs.json>
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; repo="$(cd -- "$here/../../.." && pwd)"
log="$here/work/render_$(basename "$1" .json).log"
cd "$here"; "$repo/output/xeen_model_remake/heavyslot.sh" 8 /snap/bin/blender --background --factory-startup --disable-autoexec --threads 4 \
  --python-exit-code 1 --python "$here/scripts/render_batch.py" -- "$1" > "$log" 2>&1 || { tail -20 "$log"; exit 1; }
grep -E "^REVIEW|^BATCH" "$log"
