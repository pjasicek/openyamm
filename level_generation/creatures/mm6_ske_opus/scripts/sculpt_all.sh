#!/usr/bin/env bash
# sculpt_all.sh [parts...]: every sculpting step side by side -> work/s_*.npz, work/tmp/sculpt_<part>.log
D="$(cd "$(dirname "$0")" && pwd)"; T="$D/../work/tmp"; [ $# = 0 ] && set -- skull ribs spine shoulder pelvis arm leg hand foot
for w in "$@"; do case $w in skull) a="skull.py";; ribs|spine|shoulder|pelvis) a="trunk.py $w";; *) a="limbs.py $w";; esac; "$D/sculpt.sh" $a > "$T/sculpt_$w.log" 2>&1 || { echo "FAILED $w"; tail -3 "$T/sculpt_$w.log"; } & done; wait
"$D/sculpt.sh" count.py
