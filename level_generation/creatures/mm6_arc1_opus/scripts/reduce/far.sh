#!/usr/bin/env bash
# far.sh <cfg>: LOD2 and LOD3 with cfg/<cfg>.json from work/lod0.glb: shapes (Blender), maps, fit onto LOD0, turned copies of open back faces -> work/reduce/build/<cfg>/closed.glb, then into the installed file -> work/reduce/cand/<cfg>.glb
set -euo pipefail
S=$(builtin cd "$(dirname "$0")" && pwd); P=$(builtin cd "$S/../.." && pwd); W=$P/work/reduce; O=$P/../opus_wave; B=$W/build/$1; mkdir -p $B $W/cand $W/tmp; export TMPDIR=$W/tmp RED=$S/cfg/$1.json OPENBLAS_NUM_THREADS=4; F=$P/../lod_repair_claude/venv/bin/python
$O/heavy3.sh 8 /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python $S/red_lods.py -- $P/work/lod0.glb $B/lods.glb > $B/lods.txt 2>&1 || { tail -5 $B/lods.txt; exit 1; }
python3 -B $P/scripts/lod_variants.py $B/lods.glb > /dev/null; $O/heavy3.sh 8 $F -u -B $P/scripts/far_maps.py $B/lods.glb $B/baked.glb > $B/maps.txt 2>&1 || { tail -5 $B/maps.txt; exit 1; }
$F -W ignore -B $S/red_fit.py $B/lods.glb $B/baked.glb $B/fitted.glb
on() { if [[ -d $HOME/oyamm-blender ]]; then "$@"; else $O/on_server.sh "$@"; fi; }      # the whole script may also run on the server
for l in LOD0 LOD1 LOD2 LOD3; do on timeout 1700 blender -b --factory-startup --threads 2 -P $P/scripts/cover.py -- $B/fitted.glb find $l 2>&1 | grep "FIND\|rror" & done; wait
python3 -B $S/red_cover.py -- $B/fitted.glb $B/closed.glb | grep COVER; $P/../claude_shared/gltf_venv/bin/python -W ignore -B $S/put_far.py $W/before/source_mm6_arc1.glb $B/closed.glb $W/cand/$1.glb
