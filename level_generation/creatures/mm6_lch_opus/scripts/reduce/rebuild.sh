#!/usr/bin/env bash
# rebuild.sh <heavy.glb> <name>: the reduction of 2026-12-23 again, from the model as the normal chain writes it (export/mm6_lch.glb after a rebuild, 11,851 / 6,910 / 2,764 / 1,708 triangles; its work/lod/lods.glb must be there)
# -> work/reduce/cand/<name>/mm6_lch.glb with 11,851 / 6,299 / 2,259 / 1,211. Installs nothing. Everything it needs is in scripts/; work/ is not in git. About 5 minutes, the bake up to 15 on a busy PC.
# Then: final_check.sh <name>, close.sh <glb> <tag> (both compare with work/reduce/before/source_mm6_lch.glb), look at the sheets, install with tools/install_model.py.
set -euo pipefail
P=$(realpath "$(dirname "$0")/../.."); S=$P/scripts/reduce; O=$(realpath "$1"); C=$P/work/reduce/cand; Q=$C/$2/near; F=$C/$2.far; V=$P/../lod_repair_claude/venv/bin/python; export OPENBLAS_NUM_THREADS=2; mkdir -p $Q $F
# LOD1 from LOD1 itself (head, crown, hands, neck, gems stay) and the shadow shapes
$V -B $S/weights.py $O own1 $Q/w1.npz | tail -1; $V -B $S/qem.py $O Lich_LOD1 $Q/lod1.npz 6300 --weights $Q/w1.npz | tail -1
$V -B $S/weights.py $O shadow $Q/ws.npz | tail -1; $V -B $S/qem.py $O Lich_LOD1 $Q/shadow.npz 4800,3400 --weights $Q/ws.npz | tail -1
[[ ${NEAR_ONLY:-} ]] && exit 0
# LOD2 and LOD3: triangles per part [LOD2, LOD3]; seen / shared / facing: the bake of the boots (see README.md)
$V -B $S/seen0.py $O
sed "s#@DIR@#$F#" > $F/far.json <<'JSON'
{
 "dir": "@DIR@",
 "bud": {"Skull": [190, 124], "Jaw": [96, 60], "Arch": [32, 16], "Teeth": [7, 5], "Crown.band": [14, 10], "Crown": [52, 32], "Tine": [56, 28], "Eye": [20, 16], "Sinew.jaw": [0, 0], "Bone.pelvis": [36, 24], "Bone.fibula": [20, 0], "Bone.radius": [16, 0], "Bone.patella": [16, 0], "Bone.humerus": [40, 1], "Bone.ulna": [28, 12], "Bone.tibia": [1, 1], "Bone.femur": [60, 1], "Hand": [240, 106], "Sinew.neck": [24, 0], "Sinew": [40, 0], "Cuirass": [180, 84], "Sleeve.outer": [76, 36], "Sleeve.inner": [30, 0], "Boot": [120, 80], "Cuff": [76, 36], "Sole": [40, 38], "Neck.collar": [0, 0], "Neck": [6, 5], "Cloth": [72, 44], "Bracer": [48, 24], "Wing": [58, 30], "Hem": [16, 0], "Rim": [36, 14], "Belt": [30, 20], "Buckle": [24, 10], "Disc": [12, 6], "Plug.neck": [24, 22], "Plug.belt": [24, 20], "Plug.boot": [12, 12], "Niche": [24, 22], "Rib": [16, 8], "Inner": [16, 8]},
 "bars": {"2": {"Bone.tibia": [5, [0.3, 0.41, 0.525]]}, "3": {"Bone.femur": [4, [0.538, 0.62, 0.78, 0.975]], "Bone.tibia": [4, [0.3, 0.522]], "Bone.humerus": [4, [1.225, 1.46]]}},
 "tube": [10, 6],
 "fingers": {"2": [3, 1], "3": [3, 2]},
 "fit": true,
 "thick": 1.15,
 "scale": {"2": {"Hand.f": 0.95, "Bone.femur": 0.85, "Bone.tibia": 0.93}, "3": {"Hand.f": 1.0, "Bone": 0.95, "Bone.femur": 1.0}},
 "nofit": ["Skull", "Jaw", "Arch", "Eye", "Tine", "Crown", "Rib", "Inner"],
 "grow": {"3": {"Inner": 1.6, "Eye": 1.5}},
 "seen": {"Cuff": 0.5, "Boot": 0.3},
 "facing": ["Cuff"],
 "shared": true
}
JSON
bash $S/far.sh $2.far
python3 -B $S/write_lod.py $F/mm6_lch.glb $C/$2/mm6_lch.glb Lich --own1 --weld 25 --set 1=$Q/lod1.npz:6300 --shadow 0=$Q/shadow.npz:4800 1=$Q/shadow.npz:3400 --merge-shadows
