#!/usr/bin/env bash
# build.sh [level ...]: collapses the given levels again (all when their lists are missing), gives LOD1 to LOD3 new reversed twins (sky.py), writes export/mm8_m432.glb (LOD_OUT: another file). MAX1, MAX2, MAX3: most twins per level; TWINS=1: new twins only.
main() {
set -euo pipefail
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm8_m432_opus; export OPENBLAS_NUM_THREADS=1 TMPDIR=$P/work/tmp; L=${LOD_DIR:-$P/work/lod}; PY="$C/claude_shared/gltf_venv/bin/python -W ignore -B"; H="bash $C/opus_wave/heavy3.sh 8"; far=""
MAX1=${MAX1:-100}; MAX2=${MAX2:-105}; MAX3=${MAX3:-90}
for l in LOD1 LOD2 LOD3; do if [[ " $* " == *" $l "* || ! -e $L/${l}_backs.npz ]]; then far="$far $l"; if [[ -e $L/${l}_backs.npz ]]; then mv "$L/${l}_backs.npz" "$L/old_${l}_backs.npz"; fi; fi; done
if [[ -n $far ]]; then
  BUILT_ONLY=1 $H $PY $P/scripts/lods.py $([[ ${TWINS:-0} = 1 ]] || echo "$@")
  for l in $far; do M=MAX${l#LOD}; $H $PY $P/scripts/reduce/sky.py ${l#LOD} built=$L/built.glb backs=${!M} | cut -c1-400; done
  BUILT_ONLY=${GEO:-} $H $PY $P/scripts/lods.py | grep -v "^target\|normals turned"
else $H $PY $P/scripts/lods.py "$@"; fi
}
main "$@"
