#!/usr/bin/env bash
# After compose_hd.py --stage final: gutter fill -> runtime build -> viewer. Usage: scripts/rebuild_all.sh <revision>
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
bash "$here/scripts/fill.sh" | tail -1 | cut -c1-100
bash "$here/scripts/build_runtime.sh" "${BLEND:-$here/work/uv_v1.blend}" 2>&1 | grep -E "RIMFACES|LOD tri|WINDING|stretching|corpse|EMISSION|Error|Trace"
bash "$here/scripts/viewer.sh" "$1" | tail -1 | cut -c1-60
