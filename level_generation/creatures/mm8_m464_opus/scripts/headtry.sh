#!/bin/bash
# hair or low step and four head pictures in one server call: headtry.sh <out.png> <steps...>
P=$(cd "$(dirname "$0")/.." && pwd); o=$1; shift
for s in "$@"; do T=6 "$P/py" $s.py > "$P/work/logs/$s.log" 2>&1 || { tail -5 "$P/work/logs/$s.log"; exit 1; }; done; tail -1 "$P/work/logs/low.log"
T=6 "$P/py" headlook.py "$o" mesh=low views=${V:-front,-36:2,left,36:2} ${X:-crop=240,60,1040,860} tint=1 cols=${C:-2}
