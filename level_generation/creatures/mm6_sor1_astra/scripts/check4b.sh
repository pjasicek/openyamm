#!/bin/bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
root="$(realpath "$p/../../..")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$p/work"
body="$p/export/mm6_sor1_astra.glb"
out="$p/review/s4b"
"$root/tools/heavy.sh" 8 "$p/../lod_repair_claude/venv/bin/python" -B "$s/check4b.py"
"$root/tools/heavy.sh" 8 python3 -B "$s/lod_gate.py" s4b
bash "$s/rebuild.sh" hem s4b
bash "$s/rebuild.sh" reimport s4b
LOD_RENDER_CULL=1 "$root/tools/heavy.sh" 16 bash "$p/../lod_repair_claude/scripts/audit.sh" "$p/work/audit4b" "$body"
cp "$p/work/audit4b/scores.tsv" "$out/"
"$root/tools/heavy.sh" 8 python3 -B "$p/../audit_mm678_20261111/lod_audit/shadow_check.py" 106.121 "$body" > "$out/shadow.json"
