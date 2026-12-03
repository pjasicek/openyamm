#!/usr/bin/env bash
set -euo pipefail
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
cd "$repo"
job="$p/scripts/job.sh"
met="$p/review/metrics"
"$job" 4 "$p/scripts/analysis.sh" > "$p/work/analysis.log" 2>&1
"$job" 4 python3 "$p/scripts/gaps.py"
"$job" 4 python3 "$p/scripts/fragments.py"
"$p/scripts/surface.sh" > "$met/surface.log"
"$p/scripts/gates.sh" > "$met/shared.log" && rc=0 || rc=$?
echo "$rc" > "$met/shared-exit.txt"
"$p/scripts/blender.sh" 4 review1_palms.py > "$met/review1-palms.log"
"$job" 4 "$p/scripts/browser.sh" check
"$job" 4 "$p/scripts/browser.sh"
"$p/scripts/runtime.sh"
"$job" 4 python3 "$p/scripts/sheets.py"
"$job" 4 python3 "$p/scripts/review1_hand_sheet.py"
sha256sum -c "$p/work/before_rework/hashes.txt" > "$met/source-check.txt"
"$job" 4 python3 "$p/scripts/receipt.py"
