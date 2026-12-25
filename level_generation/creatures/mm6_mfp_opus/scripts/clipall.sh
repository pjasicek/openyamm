#!/bin/bash
# body clips: Standing first, then the others side by side, merged; then cape and hair. clipall.sh [names]
export T=1; D=$(cd "$(dirname "$0")/.." && pwd); export TMPDIR=$D/work/tmp; N=${*:-"Cast Hit Walking Jog Fidget Death"}; L=$D/work/logs
"$D/py" clips.py Standing > "$L/clip_Standing.log" 2>&1
for n in $N; do CLIP_OUT=clip_$n "$D/py" clips.py $n > "$L/clip_$n.log" 2>&1 & done; wait
"$D/py" merge_clips.py body $N
tail -n 3 "$L/clip_Standing.log"; for n in $N; do echo "-- $n"; grep -v "pelvis from\|guard" "$L/clip_$n.log" | tail -n 12; done
