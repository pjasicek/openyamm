#!/usr/bin/env bash
# L6 head route: the build without head maps must equal today's. Side build of <family> into work/*_nohead.glb (export
# untouched), then sha256 and glb_diff against the current work/tiers.glb (and tiers_cut.glb when cut).
# Usage: nohead_proof.sh <family> "<paints>" <a> <b> <c>
set -euo pipefail
f=$1
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
P=$C/rob_${f}_claude
L6_TAG=_nohead L6_OUT=$P/work/l6_nohead_check.glb L6_CUT_REPORT=$P/work/cut_pieces_report_nohead.json \
    bash $C/rise_of_baa/scripts/l6_build.sh "$@"
sha256sum $P/work/tiers.glb $P/work/tiers_nohead.glb
python3 $P/scripts/glb_diff.py $P/work/tiers.glb $P/work/tiers_nohead.glb | tail -3
if [ -f $P/work/tiers_cut.glb ]; then
    sha256sum $P/work/tiers_cut.glb $P/work/tiers_cut_nohead.glb
    python3 $P/scripts/glb_diff.py $P/work/tiers_cut.glb $P/work/tiers_cut_nohead.glb | tail -3
    cmp $P/review/cut_pieces_report.json $P/work/cut_pieces_report_nohead.json && echo "cut report identical"
fi
