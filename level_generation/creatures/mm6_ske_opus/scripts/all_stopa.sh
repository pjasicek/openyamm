#!/usr/bin/env bash
# all_stopa.sh: after any change of a part or clip: export, stills, gates, holes, clearances, clip strips and path on one and the same mesh
S="$(cd "$(dirname "$0")" && pwd)"; P="$S/.."; export OPENBLAS_NUM_THREADS=2
python3 "$S/export.py" | grep tri
"$S/stopa.sh" > "$P/work/tmp/stopa.log" 2>&1; tail -1 "$P/work/tmp/stopa.log"
"$S/films.sh" > "$P/work/tmp/films.log" 2>&1; tail -2 "$P/work/tmp/films.log"
python3 "$S/bodycheck.py" > "$P/work/tmp/bodycheck_new.txt"; python3 "$S/path.py" | tail -1; echo all done
