#!/usr/bin/env bash
# toad ladder e: sets c (lids, brows, right ridge kept + the c3 error lock), distance guard 2.5 / 3 mm every 10 Hz pose
cd "$(dirname "$0")/.."
export MP_NODE=Toad MP_KEPT_PRIMS=Mouth MP_TEX_MAX=100 MP_TEX_MEAN=45 MP_AUDIT=1 MP_W5=4 SETS=c MP_GROUPS=1:0.5,2:0.5,3:0.5,4:0.5,5:0.5,6:0.5 MP_SEAM_GROUPS=0,1,2,3,4,5,6 MP_DSTEP=1
HS=/home/pjasicek/github/OpenYAMM/output/xeen_model_remake/heavyslot.sh
for d in 2.5 3; do
  t=${d/./}
  MP_DMAX_MM=$d MP_PFX=e${t}_ timeout 3000 $HS 8 ../claude_shared/gltf_venv/bin/python -W ignore scripts/mpqem.py work/before/xeen_toad.glb 0.5 > work/mp_e$t.log 2>&1
  grep STEP work/mp_e$t.log
  MP_NODE=Toad scripts/runtime_count.sh work/before/xeen_toad.glb work/mp_e${t}_r50.npz 2>&1 | grep -E "^node"
  ERR_DUMP=work/err_e$t.json ../claude_shared/gltf_venv/bin/python -W ignore scripts/err_np.py work/before/xeen_toad.glb Toad work/mp_e${t}_r50.npz work/glb_sets_c.npz 2>&1 | grep -v Unexpected | sed "s/^/E$t /"
  r=$(python3 -c "print(int(round($d*10)))"); cp work/mesh_e${t}_r50.npz work/mesh_r$r.npz
done
REA_INFLUENCES=4 REA_METHOD=texture REA_RATIOS=0.25,0.3 $HS 8 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 -P scripts/reduce_ladder.py > work/ladder_e.log 2>&1
REA_HEIGHT_M=0.85 ../claude_shared/gltf_venv/bin/python -W ignore scripts/compare_ladder.py > work/compare_e.log 2>&1
cp work/selection.json work/selection_e.json; cp review/ladder_sheet.png review/ladder_sheet_e.png; cp work/ladder.blend work/ladder_e.blend
python3 -c "
import json; d=json.load(open('work/selection_e.json')); print(d['thresholds_mm'])
for k,c in d['ladder'].items(): print(k,c['tris'],c['open_edges'],c['p99_mm'],c['max_mm'],c['worst_at'],c['iou_min'],c['ssim_mean'],c['pass'])"
echo EDONE
