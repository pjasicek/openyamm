#!/usr/bin/env bash
# gates.sh <glb> <tag>: see-through rays of LOD1-3 on the bench server -> work/reduce/build/see_<tag>_LOD*.txt
S=$(builtin cd "$(dirname "$0")" && pwd); P=$(builtin cd "$S/../.." && pwd); W=$P/work/reduce; C=$P/..; export TMPDIR=$W/tmp
for l in LOD1 LOD2 LOD3; do $C/opus_wave/on_server.sh $P/scripts/shim/blender --background --factory-startup --threads 2 --python $C/opus_wave/see_through.py -- $1 $l > $W/build/see_$2_$l.txt 2>&1 & done; wait; grep -h "SEE M" $W/build/see_$2_LOD?.txt
