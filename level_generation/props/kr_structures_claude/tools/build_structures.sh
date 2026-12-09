#!/bin/bash
# Build lane P's structure GLBs (out/) and set pieces (export/) in one Blender heavy slot:
#   tools/build_structures.sh [models/x.py ...]     (default: every models/*.py and setpieces/*.py)
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
slot=/home/pjasicek/github/OpenYAMM/level_generation/props/kr_structures_claude/tools/p_heavy.sh
cd "$here"
if [[ $# -eq 0 ]]; then set -- models/*.py $(ls setpieces/*.py 2>/dev/null | grep -v '/_' || true); fi
# Cap 4 GB (stint 3): these scripts export a few hundred faces each and stay under 1 GB; the cap is a hard limit
# (tools/heavy.sh kills the job above it), and with it the job also starts when 40 GB are not free.
"$slot" 4 "$here/tools/blend.sh" "$@"
