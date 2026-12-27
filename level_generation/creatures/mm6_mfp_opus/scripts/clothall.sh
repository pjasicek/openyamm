#!/bin/bash
# skirt, braid and earrings of every clip, side by side: clothall.sh [names]; Standing first, the others start from its cloth
export T=1; D=$(cd "$(dirname "$0")/.." && pwd); export TMPDIR=$D/work/tmp; N=${*:-"Standing Walk2 Jog Sprint Attack Hit Fidget Death"}; L=$D/work/logs; mkdir -p "$L"
case " $N " in *" Standing "*) CLIP_OUT=cloth_Standing "$D/py" cloth.py Standing > "$L/cloth_Standing.log" 2>&1;; esac
for n in $N; do [ $n = Standing ] || CLIP_OUT=cloth_$n "$D/py" cloth.py $n > "$L/cloth_$n.log" 2>&1 & done; wait
"$D/py" merge_clips.py cloth $N; for n in $N; do tail -n 3 "$L/cloth_$n.log" | cut -c1-600; done
