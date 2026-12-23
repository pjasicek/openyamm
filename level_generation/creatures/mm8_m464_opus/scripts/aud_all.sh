#!/bin/bash
D=$(cd "$(dirname "$0")/.." && pwd); PY="$D/py"
"$PY" audition.py aud2 $(cat "$D/work/aud2_clips.txt") > "$D/work/logs/aud2.log" 2>&1 && "$PY" strip.py aud2 review/aud2.png all n=11 res=230 &
"$PY" audition.py aud3 $(cat "$D/work/aud3_clips.txt") > "$D/work/logs/aud3.log" 2>&1; "$PY" strip.py aud3 review/aud3.png all n=11 res=230 size=2.4
wait; cat "$D"/work/logs/aud[23].log
