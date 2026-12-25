#!/usr/bin/env bash
# boards_b.sh [names]: textured pictures for STOP B from export/ (boards_b.py)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_bar1_opus; Y="$P/../claude_shared/gltf_venv/bin/python -W ignore"
$Y $P/scripts/boards_b.py list "$@" | while read -r n t s; do bash $P/scripts/tv.sh ${PX:-560} $P/work/lod0.glb $P/work/tmp/sb_$n.png $t $s < /dev/null | grep -v VIEW; done
$Y $P/scripts/boards_b.py make "$@"
