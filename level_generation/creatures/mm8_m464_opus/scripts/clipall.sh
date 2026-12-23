#!/bin/bash
export TMPDIR="$(cd "$(dirname "$0")/.." && pwd)/work/tmp"
# all clips: Standing first, then the others side by side, then merged. clipall.sh [names]
HIP=${HIP-Standing}; export T=1; D=$(cd "$(dirname "$0")/.." && pwd); N=${*:-"Attack Hit Walking Running Fidget Death"}
"$D/py" clips.py $HIP > "$D/work/logs/clip_Standing.log" 2>&1
for n in $N; do CLIP_OUT=clip_$n "$D/py" clips.py $n > "$D/work/logs/clip_$n.log" 2>&1 & done; wait
"$D/py" merge_clips.py; cat "$D"/work/logs/clip_Standing.log; for n in $N; do cat "$D/work/logs/clip_$n.log"; done
