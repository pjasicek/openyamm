#!/usr/bin/env bash
# Uniform/grouped ladder for one part: ladder.sh <part> <name> '<groups json with RATIO placeholder>' r1 r2 ...
# -> work/<part>_<name><r>.npz, work/cand/pl_<part>_<name><r>.glb, renders and sheets work/renders/<part>_<name>_{tex,clay}.jpg
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$here"
py=/home/pjasicek/github/OpenYAMM/level_generation/creatures/lod_repair_claude/venv/bin/python
part=$1; name=$2; spec=$3; shift 3
glbs=(work/before/export/pl_$part.glb); labels=(pl_$part=source)
for r in "$@"; do
    tag=$name$r
    $py scripts/reduce.py "$part" "$tag" "${spec//RATIO/0.$r}"
    python3 scripts/cand_glb.py "$part" "$tag" > /dev/null
    glbs+=(work/cand/pl_${part}_$tag.glb); labels+=(pl_${part}_$tag=$tag)
done
for m in tex clay; do
    /home/pjasicek/github/OpenYAMM/tools/heavy.sh 16 /snap/bin/blender -b --factory-startup --python scripts/render_many.py -- \
        work/renders/$part $m ${CELL:-300} "${glbs[@]}" > work/renders/${part}_$name.$m.log 2>&1
    python3 scripts/sheet.py work/renders/${part}_${name}_$m.jpg work/renders/$part $m "${labels[@]}" > /dev/null
done
echo "LADDER $part $name done"
