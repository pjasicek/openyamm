#!/bin/bash
# face chain: face_fit -> body -> marks -> head -> jaw correction -> head
D=$(cd "$(dirname "$0")/.." && pwd); set -e; cd "$D"
[ "$1" = fit ] && { echo '[[500, 0], [900, 0]]' > scripts/face_jaw.json; ./py face_fit.py | grep rms; ./py body.py | grep scale; ./py face_marks.py > work/logs/marks.log; ./py head.py > work/logs/head.log; ./py face_jaw.py; }
./py face_marks.py > work/logs/marks.log; ./py head.py | tee work/logs/head.log | grep wrap
