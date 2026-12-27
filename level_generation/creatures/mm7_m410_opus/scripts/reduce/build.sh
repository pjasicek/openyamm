#!/usr/bin/env bash
# build.sh <tag> [level ...]: a lighter candidate -> work/reduce/cand/<tag>/mm7_m410.glb. Budgets, kept parts, weights, fit and caps with linings through LOD_SET, LOD_KEEP, LOD_W, LOD_FIT, LOD_CAP. Levels not named keep the lists of FROM (default work/lod).
# LOD0 keeps its lining of 24 December. The linings of LOD1 to LOD3 are chosen anew for the named levels, over every frame (sky.py) and lining.py's fine rays.
main() {
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m410_opus; C=$P/..; t=$1; shift; export LOD_DIR=$P/work/reduce/lod_$t LOD_OUT=$P/work/reduce/lod_$t/unlined.glb TMPDIR=$P/work/reduce/tmp OPENBLAS_NUM_THREADS=1; F=${FROM:-$P/work/lod}; O=$P/work/reduce/cand/$t; mkdir -p $LOD_DIR $O; PY="$C/claude_shared/gltf_venv/bin/python -W ignore -B"; H="bash $C/opus_wave/heavy3.sh"
cp $P/work/before_reduce/lining_LOD0.json $LOD_DIR/
for k in LOD1 LOD2 LOD3 S0 S1 S2 S3; do case " $* " in *" $k "*) ;; *) for f in $k.npz lining_$k.json lining_all_$k.json; do if [[ -f $F/$f && $F != "$LOD_DIR" ]]; then cp $F/$f $LOD_DIR/; fi; done;; esac; done
$H 12 $PY $P/scripts/lods.py "$@" > $LOD_DIR/lods.log 2>&1 || { tail -5 $LOD_DIR/lods.log; exit 1; }
for k in "$@"; do case $k in LOD?) $H 4 $PY $P/scripts/reduce/sky.py ${k#LOD} bare=$LOD_OUT backs=$LOD_DIR/lining_all_$k.json | cut -c1-330; $H 4 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 --python $P/scripts/lining.py -- $LOD_OUT $k $LOD_DIR/lining_$k.json | grep "^LINING";; esac; done
$PY $P/scripts/add_lining.py $LOD_OUT $O/mm7_m410.glb; grep "^LOD. [0-9]\|^S. [0-9]" $LOD_DIR/lods.log | cut -c1-420
}
main "$@"
