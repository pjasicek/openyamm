#!/usr/bin/env bash
# gates.sh <glb> <tag> [LOD1 ...]: see-through rays per level on the bench server -> work/reduce/build/see_<tag>_LOD*.txt (compare with see_old_*: the installed file under the same conditions)
S=$(builtin cd "$(dirname "$0")" && pwd); P=$(builtin cd "$S/../.." && pwd); W=$P/work/reduce; O=$P/../opus_wave; g=$1; t=$2; shift 2; export TMPDIR=$W/tmp
for l in ${@:-LOD1 LOD2 LOD3}; do ( r=75; while [[ $r == 75 ]]; do $O/on_server.sh /snap/bin/blender --background --factory-startup --threads 2 --python $O/see_through.py -- $g $l > $W/build/see_${t}_$l.txt 2>&1; r=$?; [[ $r == 75 ]] && sleep 20; done ) & done; wait; grep -h "SEE [AM]" $W/build/see_${t}_LOD?.txt
