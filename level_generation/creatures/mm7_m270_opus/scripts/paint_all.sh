#!/bin/bash
# paint_all.sh <set> ...: Codex paints the sets side by side (codex_slot.sh holds the common limit); a set waits until all its renders are there
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m270_opus
one() { n=$(python3 -B -c "import sys; sys.path.insert(0, '$P/scripts'); from sets import S; print(' '.join(S['$1']['views']))"); for v in $n; do for i in $(seq 1 1500); do [ -s $P/work/repaint/$1_$v.png ] && break; sleep 1; done; done; sleep 3; bash $P/scripts/codex_repaint.sh $1; }
for s in "$@"; do one $s & done; wait
