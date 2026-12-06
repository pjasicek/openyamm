#!/bin/bash
set -euo pipefail
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
cd "$repo"
export TMPDIR="$p/work/tmp" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=4 PYTHONDONTWRITEBYTECODE=1
for d in SPIDER SPIDER2; do PYTHONPATH="$p/../claude_shared/gltf_venv/lib/python3.14/site-packages" python3 tools/mm9_import_discovery/convert_abc_model.py "$p/work/$d.abc" "$p/work/donors/$d" --id "$d" --scale .02; done
bash "$p/scripts/layout.sh"
