#!/usr/bin/env bash
# Set a failed (never painted) layout aside and run the prop again. Usage: scripts/relayout.sh <prop>...
cd "$(dirname "$0")/.."
for p in "$@"; do
  (
    n=$(ls -d work/$p/layout_v0_* 2>/dev/null | wc -l)
    keep=work/$p/layout_v0_$n; mkdir -p $keep
    mv meshy/$p/upload_v1.glb work/$p/uv.blend work/$p/uv_report.json work/$p/upload_mat.glb work/$p/upload_quality.* $keep/ 2>/dev/null
    scripts/run_prop.sh $p > work/$p/run.log 2>&1
    echo "PIPE $p rc=$?" >> work/pipeline.log
  ) &
done
wait
