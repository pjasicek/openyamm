#!/usr/bin/env bash
# The LOD1 seam loop alone on a tier's v7 LOD0 (v8 escape-point fallback trial). Usage: lod1_try.sh <tier a|b|c>
set -uo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_plate_woman_n_claude
t="$1"; name=rob_plate_woman; [[ "$t" != a ]] && name=rob_plate_woman_$t
export TOKEN=$(cat $P/scripts/l10_lease_token.txt)
flock $P/work/lod1_loop.lock bash $P/scripts/lod1_seam_loop.sh $P/export/${name}_lod0.glb $P/work/probe/lods_${t}_try.glb
echo "loop exit $?"
