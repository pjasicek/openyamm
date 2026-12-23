#!/bin/bash
export TMPDIR="$(cd "$(dirname "$0")/.." && pwd)/work/tmp"
D=$(cd "$(dirname "$0")/.." && pwd); export T=1; for c in Standing Attack Hit Walking Running Fidget Death Dead; do "$D/py" gates.py $c > "$D/work/logs/g_$c.log" 2>&1 & done; wait; cat "$D"/work/logs/g_*.log
