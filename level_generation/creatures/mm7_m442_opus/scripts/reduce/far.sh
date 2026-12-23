#!/usr/bin/env bash
# far.sh <name>: LOD2 and LOD3 with the budgets of work/reduce/<name>/lods.json (same form as scripts/lods.json) through the project's own steps, in a working copy work/reduce/<name>/proj, so that nothing of the project is
# overwritten -> work/reduce/<name>/far.glb (still the build's own LOD0, LOD1 and clips; base.py puts the far levels on the installed file)
set -euo pipefail; P=$(realpath "$(dirname "$0")/../.."); C=$(realpath $P/..); O=$P/work/reduce/$1; Q=$O/proj; mkdir -p $Q/scripts $Q/work/{lod,maps,logs,tmp} $Q/export
for f in far_geo far_uv far_maps far_ramps export geo raster; do sed "s#P\.parents\[2\]#__import__('pathlib').Path('$(realpath $C/../..)')#g; s#P\.parent\b#__import__('pathlib').Path('$C')#g" $P/scripts/$f.py > $Q/scripts/$f.py; done
sed "s#^export TMPDIR=.*#export TMPDIR=$P/work/tmp#; s#H=\$D/../../opus_wave/heavy3.sh#H=$C/opus_wave/heavy3.sh#" $P/scripts/b.sh > $Q/scripts/b.sh; cp $O/lods.json $Q/scripts/lods.json
for f in $P/work/*; do case ${f##*/} in lod|maps|logs|tmp|reduce|backup*|before*|model_base.glb|whole*.glb|sickle_base.glb) ;; *) ln -sfn $f $Q/work/;; esac; done; for f in $P/work/maps/*; do case $f in *lod*|*tier*|*ramps_all*) ;; *) ln -sfn $f $Q/work/maps/;; esac; done; sed -i "s#T\['limit'\]\[str(level)\] - len(f))#max(T['limit'][str(level)] - len(f), 0))#" $Q/scripts/far_geo.py      # a count above the limit gave every twin, not none
ln -sfn $P/work/lod/far1.npz $Q/work/lod/far1.npz
bash $Q/scripts/b.sh "far_geo.py 2 3" | grep -E "FAR|TWINS|rror" | cut -c1-330; bash $Q/scripts/b.sh "far_uv.py 2" "far_uv.py 3" | grep -E "UV far|->|rror" | cut -c1-200
PY="$C/claude_shared/gltf_venv/bin/python -B -W ignore"; python3 -B $Q/scripts/far_maps.py > $Q/work/logs/far_maps.log; python3 -B $Q/scripts/far_ramps.py > $Q/work/logs/far_ramps.log; $PY $Q/scripts/export.py | tail -1; python3 -B $C/claude_shared/region_variants.py $Q/work/model_base.glb $O/far.glb $Q/work/maps/ramps_all.json | tail -1
