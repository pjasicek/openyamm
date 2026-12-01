#!/usr/bin/env bash
# Gates of the finished export against the installed source (review/gates/): runtime count after the installer's back-face
# split, variants on every LOD and shadow LOD, base materials/clips/Tongue unchanged, UV chart audit, texture quality,
# winding, the toad's D-118 clip gates (GLB version), lod_check (heights, floor, stretched faces at every LOD, every frame),
# shadow check (scale 120). Usage: scripts/gates.sh <mp npz tag, e.g. mp_e25_r50>
set -u
cd "$(dirname "$0")/.."; R=/home/pjasicek/github/OpenYAMM; D=review/gates; mkdir -p $D
G="../claude_shared/gltf_venv/bin/python -W ignore"; LV=../lod_repair_claude/venv/bin/python
HS=$R/output/xeen_model_remake/heavyslot.sh
cp export/xeen_toad.glb work/rt/export_check.glb; python3 $R/tools/model_backface_split.py work/rt/export_check.glb > $D/runtime.txt
python3 scripts/glb_meshes.py work/rt/export_check.glb | grep "^node" >> $D/runtime.txt
$G - > $D/variants.txt 2>&1 <<'PY'
import sys; sys.path.insert(0,'scripts'); import bglbio as gb
for path in ('work/before/xeen_toad.glb','export/xeen_toad.glb'):
    d,b=gb.read(path); m0=d['meshes'][d['nodes'][23]['mesh']]; ex=m0['extras']; out=[]
    for name,idx in [('L0',d['nodes'][23]['mesh'])]+[(f'L{i+1}',j) for i,j in enumerate(ex['openyamm_lods'])]+[(f'S{i}',j) for i,j in enumerate(ex['openyamm_shadow_lods'])]:
        out.append(name+':'+'/'.join(f"{d['materials'][p['material']]['name']}[{len(p.get('extensions',{}).get('KHR_materials_variants',{}).get('mappings',[]))}]" for p in d['meshes'][idx]['primitives']))
    print(path, ' '.join(out))
PY
$LV scripts/same_base.py work/before/xeen_toad.glb export/xeen_toad.glb > $D/same_base.txt 2>&1
$G scripts/geo_same.py work/before/xeen_toad.glb export/xeen_toad.glb Tongue > $D/tongue_clips_same.txt 2>&1
$G ../claude_shared/reduction_uv_audit.py export/xeen_toad.glb work/before/xeen_toad.glb --json $D/uv_audit.json > $D/uv_audit.txt 2>&1
$G ../claude_shared/texture_quality.py export/xeen_toad.glb > $D/texture_quality_export.txt 2>&1
$G ../claude_shared/texture_quality.py work/before/xeen_toad.glb > $D/texture_quality_before.txt 2>&1
python3 $R/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py export/xeen_toad.glb > $D/winding.txt 2>&1
$G scripts/clip_gates_glb.py work/before/xeen_toad.glb "" $D/clip_gates_installed.json > $D/clip_gates_installed.txt 2>&1
$G scripts/clip_gates_glb.py work/before/xeen_toad.glb work/$1.npz $D/clip_gates_reduced.json > $D/clip_gates_reduced.txt 2>&1
for x in "work/before/xeen_toad.glb installed" "export/xeen_toad.glb reduced"; do set -- $x
  REA_NODE=Toad $HS 8 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 -P scripts/lod_check.py -- $PWD/$1 $2 > /dev/null 2>&1
  cp work/lod_check_$2.json $D/; done
for f in work/before/xeen_toad.glb export/xeen_toad.glb; do $LV ../audit_mm678_20261111/lod_audit/shadow_check.py 120 $f 2>&1 | grep -v RuntimeWarning; done > $D/shadow.txt
echo GATESDONE
