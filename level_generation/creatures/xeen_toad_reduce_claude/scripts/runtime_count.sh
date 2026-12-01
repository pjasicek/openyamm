#!/usr/bin/env bash
# Runtime LOD0 triangle count of a mpqem step: swap_mp.py into the installed GLB (LOD0 only), then the installer's
# back-face split (tools/model_backface_split.py) on that scratch copy. Usage: MP_NODE=Witch runtime_count.sh <glb> <mp.npz>
set -euo pipefail
cd "$(dirname "$0")/.."; R=/home/pjasicek/github/OpenYAMM
o=work/rt/$(basename $2 .npz).glb
../claude_shared/gltf_venv/bin/python -W ignore scripts/swap_mp.py $1 $2 $o 2>&1 | grep -v Unexpected | tail -1
python3 $R/tools/model_backface_split.py $o | tail -1
python3 scripts/glb_meshes.py $o | head -1
