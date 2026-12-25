#!/usr/bin/env bash
# finish.sh [in.glb out.glb]: last step after lods.py, which builds every level from the full LOD0: puts the lighter LOD0 in and gives Walk2 and Run2 their second names Walking and Running (mods bind the old names). Default: export/mm6_dwa1.glb in place
set -euo pipefail; P=$(dirname "$(dirname "$(readlink -f "$0")")"); PY="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"; T=$P/work/tmp; I=${1:-$P/export/mm6_dwa1.glb}; O=${2:-$P/export/mm6_dwa1.glb}
cmp -s $P/work/lod/vertices.sha256 $P/work/reduce/lod0/vertices.sha256 || { echo "the mesh changed: run reduce/seen.py and reduce/lod0_try.py 3,25,4 again, look at the result, then copy work/lod/vertices.sha256 to work/reduce/lod0/"; exit 1; }
$PY $P/scripts/reduce/lod0_swap.py $I $P/work/reduce/lod0/L0.npz tris_10600 $T/fin1.glb
python3 -B $P/../claude_shared/add_clip_alias.py $T/fin1.glb $T/fin2.glb Walk2 Walking; python3 -B $P/../claude_shared/add_clip_alias.py $T/fin2.glb $T/fin3.glb Run2 Running; mv $T/fin3.glb $O
