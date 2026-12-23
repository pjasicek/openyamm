#!/usr/bin/env bash
# recover.sh <built cfg> <new cfg>: only the closing step of far.sh again, with the caps of cfg/<new cfg>.json (same shapes and maps as the built one) -> work/reduce/cand/<new cfg>.glb
set -euo pipefail
S=$(builtin cd "$(dirname "$0")" && pwd); P=$(builtin cd "$S/../.." && pwd); W=$P/work/reduce; export TMPDIR=$W/tmp RED=$S/cfg/$2.json; A=$W/build/$1; B=$W/build/$2; mkdir -p $B; cp $A/fitted.glb $B/; for f in $A/fitted.glb.LOD*.json $A/closed*.LOD?.json $A/*.LOD?.json; do [[ -f $f ]] && cp $f $B/; done
python3 -B $S/red_cover.py -- $B/fitted.glb $B/closed.glb | grep "COVER.*LOD[23]"; $P/../claude_shared/gltf_venv/bin/python -W ignore -B $S/put_far.py $W/before/source_mm6_arc1.glb $B/closed.glb $W/cand/$2.glb
