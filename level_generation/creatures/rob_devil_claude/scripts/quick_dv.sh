#!/usr/bin/env bash
# Untextured clip check: export the blend, MM9 clips, half-joint helpers, the fist, the whip. Usage: quick_dv.sh <blend> <tag>
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; G="$here/../claude_shared/gltf_venv/bin/python"
cd "$here"; B="$1"; T="$2"
Q() { "$@" 2>&1 | grep -v "Unexpected value\|RuntimeWarning" ; }
bash scripts/B.sh export_quick.py "$B" "$here/work/${T}_body.glb"
Q "$G" scripts/clips_mm9.py work/${T}_body.glb work/${T}_c0.glb scripts/roles_dv.json work/${T}_clips.json | tail -1 | cut -c1-200
Q "$G" scripts/half_keys.py work/${T}_c0.glb work/${T}_c1.glb | tail -1
Q "$G" scripts/fist_dv.py keys work/${T}_c1.glb work/${T}_c2.glb work/fist.json | tail -1
Q "$G" scripts/whip_keys.py work/${T}_c2.glb work/${T}_clips.glb scripts/whip_cfg.json work/${T}_whip.json | tail -1 | cut -c1-400
