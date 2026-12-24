#!/bin/bash
# the painted pictures onto the UVs, then the runtime maps: paintmaps.sh [Body Head Quiver]
D=$(cd "$(dirname "$0")/.." && pwd); L=$D/work/logs; S=${@:-Body Head Quiver}
for s in $S; do (T=5 "$D/py" project_paint.py $s > $L/pp_$s.log 2>&1; T=5 "$D/py" compose.py $s > $L/compose_$s.log 2>&1) & done; wait
cat $(for s in $S; do echo $L/pp_$s.log $L/compose_$s.log; done) | grep "rror\|mended\|caught"; "$D/py" compose.py ramps
